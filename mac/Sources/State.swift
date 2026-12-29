import AppKit
import SwiftUI

enum Screen: Int, CaseIterable, Identifiable {
    case diagnosis, copy, serial, sound, unlock, drivers, boot, undo
    var id: Int { rawValue }
    var title: String {
        switch self {
        case .diagnosis: return L("Diagnóstico")
        case .copy: return L("Copiar EFI para o SSD")
        case .serial: return L("Serial novo")
        case .sound: return L("Som")
        case .unlock: return L("Liberar app bloqueado")
        case .drivers: return L("Drivers de teste")
        case .boot: return L("Inicialização limpa")
        case .undo: return L("Desfazer mudanças")
        }
    }
    var icon: String {
        switch self {
        case .diagnosis: return "waveform.path.ecg"
        case .copy: return "internaldrive"
        case .serial: return "number"
        case .sound: return "speaker.wave.2"
        case .unlock: return "lock.open"
        case .drivers: return "cpu"
        case .boot: return "power"
        case .undo: return "arrow.uturn.backward"
        }
    }
}

struct Confirm {
    let title: String
    let changes: [String]
    var warning: String?
    let button: String
    let action: () -> Void
}

struct Loaded { var config: Config?; var windows = false }

final class Model: ObservableObject {
    @Published var lang = Lang.code
    @Published var screen = Screen.diagnosis
    @Published var visited: Set<Int> = []
    @Published var ssd: Place?
    @Published var usb: [Place] = []
    @Published var scanned = false
    @Published var loaded: [String: Loaded] = [:]
    @Published var chosen: String?           // partição em que as telas mexem
    @Published var confirm: Confirm?
    @Published var backups: [Backup] = []
    @Published var checks: [Check] = []

    // Andamento da tarefa atual
    @Published var running = false
    @Published var readOnly = false
    @Published var jobScreen: Screen?
    @Published var log: [String] = []
    @Published var step: String?
    @Published var result: (ok: Bool, text: String)?

    var places: [Place] { [ssd].compactMap { $0 } + usb }
    var place: Place? { places.first { $0.part == chosen } ?? places.first }
    var config: Config? { place.flatMap { loaded[$0.part]?.config } }

    func setLang(_ code: String) {
        Lang.code = code
        UserDefaults.standard.set(code, forKey: "lang")
        lang = code
        diagnose()
    }

    func scan() {
        offMain {
            let ssd = findSSD()
            let usb = findUSB(except: ssd)
            let backups = Backup.all()
            onMain {
                self.ssd = ssd
                self.usb = usb
                self.backups = backups
                self.scanned = true
                for p in usb where self.loaded[p.part] == nil { self.readUSB(p) }
                // Enquanto o SSD não tem OpenCore, o pendrive é a escolha natural.
                if self.chosen == nil || !self.places.contains(where: { $0.part == self.chosen }) {
                    self.chosen = usb.first?.part ?? ssd?.part
                }
            }
        }
    }

    private func readUSB(_ p: Place) {
        guard let v = p.volume, let data = try? Data(contentsOf: v.appendingPathComponent("EFI/OC/config.plist")) else { return }
        loaded[p.part] = Loaded(config: try? Config(data: data))
    }

    func diagnose() { offMain { let c = runChecks(); onMain { self.checks = c } } }

    // MARK: tarefas

    private func workDir() throws -> URL {
        let d = FileManager.default.temporaryDirectory.appendingPathComponent("hbf-" + UUID().uuidString)
        try FileManager.default.createDirectory(at: d, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
        return d
    }

    /// Roda o efi-helper.sh e mostra a saída enquanto ele trabalha.
    /// `prepare` devolve os argumentos; `finish` recebe a pasta de trabalho se deu certo.
    private func job(_ screen: Screen, readOnly: Bool = false, admin: Bool, prompt: String, done: String,
                     prepare: @escaping (URL) throws -> [String], finish: @escaping (URL) -> Void,
                     failed: @escaping () -> Void = {}) {
        guard !running else { return }
        running = true; self.readOnly = readOnly; jobScreen = screen; log = []; step = nil; result = nil
        offMain {
            var work: URL?
            var outcome: (Bool, String) = (false, L("A tarefa falhou. Nada foi mudado."))
            do {
                let w = try self.workDir()
                work = w
                // O helper e a origem vão para uma pasta local: o administrador não depende do pendrive.
                let helper = w.appendingPathComponent("efi-helper.sh")
                try FileManager.default.copyItem(at: resources.appendingPathComponent("efi-helper.sh"), to: helper)
                let args = try prepare(w)
                let logFile = w.appendingPathComponent("log.txt")
                FileManager.default.createFile(atPath: logFile.path, contents: nil)
                let cmd = "HBF_OWNER=\(getuid()) HBF_LANG=\(Lang.code) /bin/bash \(shellQuote(helper.path)) "
                    + args.map(shellQuote).joined(separator: " ") + " > \(shellQuote(logFile.path)) 2>&1"
                let stop = self.follow(logFile)
                let out: Output
                if admin && testEnv["HBF_TEST_DISK"] == nil {
                    out = run("/usr/bin/osascript", ["-e", "on run argv", "-e",
                        "do shell script (item 1 of argv) with prompt (item 2 of argv) with administrator privileges",
                        "-e", "end run", cmd, prompt])
                } else {
                    out = run("/bin/bash", ["-c", cmd])
                }
                stop()
                let text = (try? String(contentsOf: logFile, encoding: .utf8)) ?? ""
                if out.code == 0 && text.contains("@step done") {
                    outcome = (true, done)
                } else if out.text.contains("-128") {
                    outcome = (false, L("Você cancelou a senha. Nada foi mudado."))
                } else if let e = text.split(separator: "\n").last(where: { $0.hasPrefix("[erro]") }) {
                    outcome = (false, String(e.dropFirst(7)))
                } else if text.contains("[!]") {
                    outcome = (false, L("Algo falhou no meio, e a EFI anterior voltou ao lugar."))
                } else if !text.isEmpty {
                    outcome = (false, L("A tarefa parou antes do fim. Leia o painel Ao vivo."))
                }
            } catch let e as AppError {
                outcome = (false, e.text)
            } catch {
                outcome = (false, error.localizedDescription)
            }
            onMain {
                if outcome.0, let w = work { finish(w) } else { failed() }
                self.running = false
                self.step = outcome.0 ? "done" : self.step
                self.result = (outcome.0, outcome.1)
                self.backups = Backup.all()
                if let w = work { try? FileManager.default.removeItem(at: w) }
            }
        }
    }

    private func follow(_ file: URL) -> () -> Void {
        let q = DispatchQueue(label: "log")
        var shown = 0
        let read = {
            let text = (try? String(contentsOf: file, encoding: .utf8)) ?? ""
            let lines = text.components(separatedBy: "\n").dropLast()
            guard lines.count > shown else { return }
            let new = Array(lines[shown...])
            shown = lines.count
            onMain {
                for l in new {
                    if l.hasPrefix("@step ") { self.step = String(l.dropFirst(6)) } else { self.log.append(l) }
                }
            }
        }
        let t = DispatchSource.makeTimerSource(queue: q)
        t.schedule(deadline: .now(), repeating: 0.15)
        t.setEventHandler(handler: read)
        t.resume()
        return { t.cancel(); q.sync(execute: read) }
    }

    private var password: String { L("O Hackintosh Builder Free precisa da senha do Mac para abrir a partição EFI.") }

    private func discardIfEmpty(_ b: Backup?) {
        if let b = b, !b.usable { try? FileManager.default.removeItem(at: b.folder) }
    }

    func readEFI(_ p: Place, on screen: Screen) {
        job(screen, readOnly: true, admin: p.kind == .ssd, prompt: password, done: L("EFI lida. Nada foi mudado."),
            prepare: { w in ["read", p.part, w.appendingPathComponent("out").path] },
            finish: { w in
                let out = w.appendingPathComponent("out")
                var l = Loaded(windows: FileManager.default.fileExists(atPath: out.appendingPathComponent("windows").path))
                if let d = try? Data(contentsOf: out.appendingPathComponent("config.plist")) { l.config = try? Config(data: d) }
                self.loaded[p.part] = l
            })
    }

    func installEFI(from source: URL, to p: Place) {
        var backup: Backup?
        job(.copy, admin: true, prompt: password,
            done: L("Pronto! Reinicie sem o pendrive e escolha o SSD na BIOS."),
            prepare: { w in
                let src = w.appendingPathComponent("EFI")
                try FileManager.default.createDirectory(at: src, withIntermediateDirectories: true)
                for d in ["OC", "BOOT"] {
                    try FileManager.default.copyItem(at: source.appendingPathComponent(d), to: src.appendingPathComponent(d))
                }
                let b = try Backup.create(place: p, what: "copy", full: true)
                backup = b
                return ["install", src.path, p.part, b.folder.path]
            },
            finish: { w in
                if let d = try? Data(contentsOf: w.appendingPathComponent("EFI/OC/config.plist")) {
                    self.loaded[p.part] = Loaded(config: try? Config(data: d))
                }
                self.chosen = p.part
            },
            failed: { self.discardIfEmpty(backup) })
    }

    func change(_ p: Place, screen: Screen, what: String, done: String, edit: @escaping (inout Config) throws -> Void) {
        guard let current = loaded[p.part]?.config else { return }
        var backup: Backup?
        job(screen, admin: p.kind == .ssd, prompt: password, done: done,
            prepare: { w in
                var c = current
                try edit(&c)
                let file = w.appendingPathComponent("config.plist")
                try c.encoded().write(to: file)
                let b = try Backup.create(place: p, what: what, full: false)
                backup = b
                return ["config", p.part, file.path, current.sha, b.folder.path]
            },
            finish: { w in
                if let d = try? Data(contentsOf: w.appendingPathComponent("config.plist")) {
                    self.loaded[p.part]?.config = try? Config(data: d)
                }
            },
            failed: { self.discardIfEmpty(backup) })
    }

    func restore(_ b: Backup, to p: Place) {
        var backup: Backup?
        job(.undo, admin: p.kind == .ssd, prompt: password, done: L("Pronto! A versão anterior está de volta."),
            prepare: { _ in
                let now = try Backup.create(place: p, what: "undo", full: b.full)
                backup = now
                return ["restore", p.part, b.folder.path, now.folder.path]
            },
            finish: { _ in
                self.loaded[p.part] = nil
                if p.kind == .usb { self.readUSB(p) }
            },
            failed: { self.discardIfEmpty(backup) })
    }
}

// MARK: - Diagnóstico (só lê)

struct Check: Identifiable {
    enum Level { case ok, warn, info }
    let id = UUID()
    let name, value: String
    var level = Level.info
}

private func profiler(_ type: String) -> [[String: Any]] {
    let out = run("/usr/sbin/system_profiler", ["-json", type])
    let obj = try? JSONSerialization.jsonObject(with: Data(out.text.utf8)) as? [String: Any]
    return obj?[type] as? [[String: Any]] ?? []
}

func runChecks() -> [Check] {
    func sys(_ k: String) -> String { run("/usr/sbin/sysctl", ["-n", k]).text.trimmingCharacters(in: .whitespacesAndNewlines) }
    let v = ProcessInfo.processInfo.operatingSystemVersion
    var out = [
        Check(name: "macOS", value: "\(v.majorVersion).\(v.minorVersion)\(v.patchVersion > 0 ? ".\(v.patchVersion)" : "")", level: .ok),
        Check(name: L("Modelo de Mac"), value: sys("hw.model")),
        Check(name: L("Processador"), value: sys("machdep.cpu.brand_string"), level: .ok),
        Check(name: L("Memória"), value: "\((Int(sys("hw.memsize")) ?? 0) / 1_073_741_824) GB", level: .ok),
    ]
    let oc = run("/usr/sbin/nvram", ["4D1FDA02-38C7-4A6A-9CC6-4BCCA8B30102:opencore-version"])
    if oc.code == 0, let ver = oc.text.split(separator: "\t").last {
        out.append(Check(name: "OpenCore", value: ver.trimmingCharacters(in: .whitespacesAndNewlines), level: .ok))
    } else {
        out.append(Check(name: "OpenCore", value: L("Não encontrado. Este Mac não iniciou pelo OpenCore."), level: .warn))
    }

    let gpus = profiler("SPDisplaysDataType")
    if gpus.isEmpty { out.append(Check(name: L("Vídeo"), value: L("Nenhuma placa reconhecida"), level: .warn)) }
    for g in gpus {
        let name = g["sppci_model"] as? String ?? g["_name"] as? String ?? "?"
        let metal = g.keys.contains { $0.lowercased().contains("metal") || $0.contains("mtlgpufamily") }
        out.append(Check(name: L("Vídeo"), value: metal ? L("{} · aceleração ligada", name) : L("{} · sem aceleração", name),
                         level: metal ? .ok : .warn))
    }

    let items = profiler("SPAudioDataType").first?["_items"] as? [[String: Any]] ?? []
    let speakers = items.filter { $0["coreaudio_device_output"] != nil }.compactMap { $0["_name"] as? String }
    out.append(Check(name: L("Som"), value: speakers.isEmpty ? L("Nenhuma saída de som. Veja a etapa Som.") : speakers.joined(separator: ", "),
                     level: speakers.isEmpty ? .warn : .ok))

    let ports = run("/usr/sbin/networksetup", ["-listallhardwareports"]).text
    let names = ports.split(separator: "\n").filter { $0.hasPrefix("Hardware Port: ") }.map { String($0.dropFirst(15)) }
        .filter { $0.contains("Wi-Fi") || $0.contains("Ethernet") || $0.contains("LAN") }
    out.append(Check(name: L("Rede"), value: names.isEmpty ? L("Nenhuma placa de rede reconhecida") : names.joined(separator: ", "),
                     level: names.isEmpty ? .warn : .ok))

    let sip = run("/usr/bin/csrutil", ["status"]).text
    let sipText = sip.contains("status: enabled") ? L("Ligada")
        : sip.contains("status: disabled") ? L("Desligada") : L("Ligada em parte, como a EFI pediu")
    out.append(Check(name: L("Proteção do sistema (SIP)"), value: sipText))
    let gate = gatekeeperOn()
    out.append(Check(name: L("Bloqueio de apps (Gatekeeper)"), value: gate ? L("Ligado") : L("Desligado"), level: gate ? .ok : .warn))
    return out
}

func gatekeeperOn() -> Bool { run("/usr/sbin/spctl", ["--status"]).text.contains("enabled") }

// MARK: - App bloqueado

struct BlockedApp {
    enum Trust { case apple, identified, unsigned, broken, revoked }
    let url: URL
    let blocked: Bool
    let trust: Trust
    let signer: String

    init(_ url: URL) {
        self.url = url
        blocked = run("/usr/bin/xattr", ["-p", "com.apple.quarantine", url.path]).code == 0
        let info = run("/usr/bin/codesign", ["-dv", "--verbose=2", url.path]).text
        let check = run("/usr/bin/codesign", ["--verify", "--deep", "--strict", url.path])
        let assess = run("/usr/sbin/spctl", ["-a", "-vv", "-t", url.pathExtension == "pkg" ? "install" : "exec", url.path]).text
        let authority = info.split(separator: "\n").first { $0.hasPrefix("Authority=") }.map { String($0.dropFirst(10)) }
        signer = authority ?? ""
        if (check.text + assess).contains("REVOKED") || assess.lowercased().contains("revoked") { trust = .revoked }
        else if url.pathExtension == "pkg" { trust = assess.contains("accepted") ? .apple : .unsigned }
        else if check.code != 0 && !check.text.contains("not signed at all") { trust = .broken }
        else if assess.contains("Notarized") || assess.contains("App Store") || assess.contains("Apple System") { trust = .apple }
        else if authority != nil { trust = .identified }
        else { trust = .unsigned }
    }

    /// Tira o bloqueio só deste item. O resto do Mac continua protegido.
    func unlock() -> String? {
        let args = ["-dr", "com.apple.quarantine", url.path]
        var out = run("/usr/bin/xattr", args)
        if BlockedApp.isBlocked(url) {
            let cmd = "/usr/bin/xattr " + args.map(shellQuote).joined(separator: " ")
            out = run("/usr/bin/osascript", ["-e", "on run argv", "-e",
                "do shell script (item 1 of argv) with prompt (item 2 of argv) with administrator privileges", "-e", "end run",
                cmd, L("O Hackintosh Builder Free precisa da senha do Mac para liberar este app.")])
        }
        guard BlockedApp.isBlocked(url) else { return nil }
        return out.text.contains("-128") ? L("Você cancelou a senha. Nada foi mudado.") : L("Não consegui liberar este app.")
    }

    static func isBlocked(_ url: URL) -> Bool { run("/usr/bin/xattr", ["-p", "com.apple.quarantine", url.path]).code == 0 }
}
