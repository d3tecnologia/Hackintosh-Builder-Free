import AppKit
import CryptoKit
import Foundation
import IOKit

// MARK: - Idioma

enum Lang {
    static var code: String = {
        if let saved = UserDefaults.standard.string(forKey: "lang") { return saved }
        return (Locale.preferredLanguages.first ?? "en").hasPrefix("pt") ? "pt" : "en"
    }()
}

/// O texto em português é a chave. `{}` é trocado pelos argumentos, em ordem.
func L(_ text: String, _ args: String...) -> String {
    var out = Lang.code == "en" ? (english[text] ?? text) : text
    for a in args {
        if let r = out.range(of: "{}") { out.replaceSubrange(r, with: a) }
    }
    return out
}

struct AppError: Error { let text: String }

// MARK: - Programas do macOS

struct Output { let code: Int32; let text: String }

@discardableResult
func run(_ path: String, _ args: [String]) -> Output {
    let p = Process()
    p.executableURL = URL(fileURLWithPath: path)
    p.arguments = args
    let pipe = Pipe()
    p.standardOutput = pipe
    p.standardError = pipe
    p.standardInput = FileHandle.nullDevice
    do { try p.run() } catch { return Output(code: -1, text: error.localizedDescription) }
    let data = pipe.fileHandleForReading.readDataToEndOfFile()
    p.waitUntilExit()
    return Output(code: p.terminationStatus, text: String(decoding: data, as: UTF8.self))
}

func plist(_ path: String, _ args: [String]) -> [String: Any] {
    let out = run(path, args)
    guard out.code == 0,
          let obj = try? PropertyListSerialization.propertyList(from: Data(out.text.utf8), format: nil)
    else { return [:] }
    return obj as? [String: Any] ?? [:]
}

func shellQuote(_ s: String) -> String { "'" + s.replacingOccurrences(of: "'", with: "'\\''") + "'" }

func sha256(_ data: Data) -> String {
    SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
}

func offMain(_ work: @escaping () -> Void) { DispatchQueue.global(qos: .userInitiated).async(execute: work) }
func onMain(_ work: @escaping () -> Void) { DispatchQueue.main.async(execute: work) }

let resources = Bundle.main.resourceURL!

#if HBF_DEBUG
let testEnv = ProcessInfo.processInfo.environment
#else
let testEnv: [String: String] = [:]
#endif

// MARK: - Onde está a EFI

struct Place: Identifiable, Equatable {
    enum Kind: String { case ssd, usb }
    let kind: Kind
    let part: String       // disk0s1
    let uuid: String
    let name: String
    var volume: URL?       // onde está montado (pendrive)
    var legacy = false     // pendrive de PC antigo (BIOS)
    var id: String { part }
    var title: String { kind == .ssd ? L("SSD do macOS") : L("Pendrive") }
}

func diskInfo(_ what: String) -> [String: Any] { plist("/usr/sbin/diskutil", ["info", "-plist", what]) }

private func partitionUUID(_ info: [String: Any]) -> String {
    (info["DiskUUID"] as? String) ?? (info["VolumeUUID"] as? String) ?? ""
}

/// A partição EFI do mesmo disco físico em que este macOS está instalado.
func findSSD() -> Place? {
    var disk: String?
    if let forced = testEnv["HBF_TEST_DISK"] {
        disk = forced
    } else {
        let stores = diskInfo("/")["APFSPhysicalStores"] as? [[String: Any]] ?? []
        guard stores.count == 1, let store = stores[0]["APFSPhysicalStore"] as? String else { return nil }
        disk = diskInfo(store)["ParentWholeDisk"] as? String
    }
    guard let whole = disk else { return nil }
    let list = plist("/usr/sbin/diskutil", ["list", "-plist", whole])
    let parts = (list["AllDisksAndPartitions"] as? [[String: Any]])?.first?["Partitions"] as? [[String: Any]] ?? []
    let efi = parts.filter { $0["Content"] as? String == "EFI" }
    guard efi.count == 1, let part = efi[0]["DeviceIdentifier"] as? String else { return nil }
    let info = diskInfo(whole)
    let size = (info["TotalSize"] as? NSNumber)?.doubleValue ?? 0
    let name = (info["MediaName"] as? String ?? whole).trimmingCharacters(in: .whitespaces)
    return Place(kind: .ssd, part: part, uuid: partitionUUID(diskInfo(part)),
                 name: "\(name) · \(Int((size / 1e9).rounded())) GB")
}

/// Volumes abertos que têm uma EFI do OpenCore, menos o SSD do macOS.
func findUSB(except ssd: Place?) -> [Place] {
    let vols = FileManager.default.mountedVolumeURLs(includingResourceValuesForKeys: nil, options: []) ?? []
    let mine = Bundle.main.bundlePath    // o pendrive de onde o app abriu vem primeiro
    let found: [Place] = vols.compactMap { v in
        guard v.path.hasPrefix("/Volumes/"), isOpenCore(v.appendingPathComponent("EFI")) else { return nil }
        let info = diskInfo(v.path)
        guard let part = info["DeviceIdentifier"] as? String, part != ssd?.part else { return nil }
        let legacy = FileManager.default.fileExists(atPath: v.appendingPathComponent("boot").path)
        return Place(kind: .usb, part: part, uuid: partitionUUID(info), name: v.lastPathComponent, volume: v, legacy: legacy)
    }
    return found.filter { mine.hasPrefix($0.volume!.path + "/") } + found.filter { !mine.hasPrefix($0.volume!.path + "/") }
}

func isOpenCore(_ efi: URL) -> Bool {
    ["OC/OpenCore.efi", "OC/config.plist", "BOOT/BOOTx64.efi"].allSatisfy {
        FileManager.default.fileExists(atPath: efi.appendingPathComponent($0).path)
    }
}

// MARK: - config.plist

struct Config {
    static let bootGUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
    var dict: [String: Any]
    let sha: String       // do arquivo como foi lido

    init(data: Data) throws {
        guard let d = try? PropertyListSerialization.propertyList(from: data, format: nil) as? [String: Any]
        else { throw AppError(text: L("O config.plist está com erro e não foi mudado.")) }
        dict = d
        sha = sha256(data)
    }

    func value(_ path: [String]) -> Any? {
        var cur: Any? = dict
        for k in path { cur = (cur as? [String: Any])?[k] }
        return cur
    }

    mutating func set(_ path: [String], _ value: Any) throws {
        func put(_ node: [String: Any], _ rest: ArraySlice<String>) throws -> [String: Any] {
            var node = node
            let key = rest.first!
            if rest.count == 1 { node[key] = value; return node }
            guard let child = node[key] as? [String: Any]
            else { throw AppError(text: L("O config.plist não tem a parte esperada ({}). Nada foi mudado.", key)) }
            node[key] = try put(child, rest.dropFirst())
            return node
        }
        dict = try put(dict, path[...])
    }

    func encoded() throws -> Data {
        guard (value(["Misc", "Security", "Vault"]) as? String ?? "Optional") == "Optional" else {
            throw AppError(text: L("Esta EFI usa o Vault do OpenCore. Mudar o config.plist impediria o boot, então nada foi mudado."))
        }
        return try PropertyListSerialization.data(fromPropertyList: dict, format: .xml, options: 0)
    }

    var bootArgs: [String] {
        (value(["NVRAM", "Add", Config.bootGUID, "boot-args"]) as? String ?? "").split(separator: " ").map(String.init)
    }

    mutating func setBootArgs(_ args: [String]) throws {
        try set(["NVRAM", "Add", Config.bootGUID, "boot-args"], args.joined(separator: " "))
        // Sem isto, o valor antigo guardado na placa-mãe continuaria valendo.
        let del = ["NVRAM", "Delete", Config.bootGUID]
        var names = value(del) as? [String] ?? []
        if !names.contains("boot-args") { names.append("boot-args"); try set(del, names) }
    }

    var verbose: Bool { bootArgs.contains("-v") }

    mutating func setVerbose(_ on: Bool) throws {
        var args = bootArgs.filter { $0 != "-v" }
        if on { args.insert("-v", at: 0) }
        try setBootArgs(args)
    }

    var alcid: Int? {
        bootArgs.last { $0.hasPrefix("alcid=") }.flatMap { Int($0.dropFirst(6)) }
    }

    mutating func setAlcid(_ id: Int) throws {
        var args = bootArgs
        let at = args.firstIndex { $0.hasPrefix("alcid=") } ?? args.count
        args.removeAll { $0.hasPrefix("alcid=") }
        args.insert("alcid=\(id)", at: min(at, args.count))
        try setBootArgs(args)
    }

    var model: String? { value(["PlatformInfo", "Generic", "SystemProductName"]) as? String }
    var serial: String? { value(["PlatformInfo", "Generic", "SystemSerialNumber"]) as? String }

    mutating func setIdentity(_ i: Identity) throws {
        guard (value(["PlatformInfo", "Automatic"]) as? Bool) != false else {
            throw AppError(text: L("Este config.plist preenche o SMBIOS à mão. O app não mexe nesse modo."))
        }
        try set(["PlatformInfo", "Generic", "SystemSerialNumber"], i.serial)
        try set(["PlatformInfo", "Generic", "MLB"], i.mlb)
        try set(["PlatformInfo", "Generic", "SystemUUID"], i.uuid)
        try set(["PlatformInfo", "Generic", "ROM"], i.rom)
    }
}

// MARK: - Serial

struct Identity { let model, serial, mlb, uuid: String; let rom: Data }

func newIdentity(model: String) throws -> Identity {
    let out = run(resources.appendingPathComponent("macserial").path, ["-g", "--model", model, "-n", "1"])
    let parts = out.text.split(separator: "\n").first?.components(separatedBy: " | ") ?? []
    guard out.code == 0, parts.count == 2, parts[0].count >= 10, parts[1].count >= 13 else {
        throw AppError(text: L("O macserial não gerou um serial para {}.", model))
    }
    return Identity(model: model, serial: parts[0].trimmingCharacters(in: .whitespaces),
                    mlb: parts[1].trimmingCharacters(in: .whitespaces),
                    uuid: UUID().uuidString, rom: ethernetAddress() ?? randomROM())
}

private func ethernetAddress() -> Data? {
    let text = run("/sbin/ifconfig", ["en0"]).text
    guard let line = text.split(separator: "\n").first(where: { $0.contains("ether ") }) else { return nil }
    let bytes = line.trimmingCharacters(in: .whitespaces).split(separator: " ")[1]
        .split(separator: ":").compactMap { UInt8($0, radix: 16) }
    return bytes.count == 6 && bytes.contains { $0 != 0 } ? Data(bytes) : nil
}

private func randomROM() -> Data {
    var b = (0..<6).map { _ in UInt8.random(in: 0...255) }
    b[0] = (b[0] & 0xFC) | 0x02
    return Data(b)
}

func signedInToICloud() -> Bool {
    run("/usr/bin/defaults", ["read", "MobileMeAccounts", "Accounts"]).text.contains("AccountID")
}

// MARK: - Peças do PC

struct PCIDevice { let vendor, device, cls: Int }

private func services(_ cls: String) -> [io_registry_entry_t] {
    var it: io_iterator_t = 0
    guard IOServiceGetMatchingServices(0, IOServiceMatching(cls), &it) == KERN_SUCCESS else { return [] }
    var out: [io_registry_entry_t] = []
    while case let s = IOIteratorNext(it), s != 0 { out.append(s) }
    IOObjectRelease(it)
    return out
}

private func property(_ s: io_registry_entry_t, _ key: String) -> Any? {
    IORegistryEntryCreateCFProperty(s, key as CFString, kCFAllocatorDefault, 0)?.takeRetainedValue()
}

func pciDevices() -> [PCIDevice] {
    services("IOPCIDevice").map { s in
        defer { IOObjectRelease(s) }
        func num(_ key: String) -> Int {
            guard let d = property(s, key) as? Data else { return 0 }
            return d.prefix(4).enumerated().reduce(0) { $0 | Int($1.element) << (8 * $1.offset) }
        }
        return PCIDevice(vendor: num("vendor-id"), device: num("device-id"), cls: num("class-code") >> 16)
    }
}

/// Chips de som achados, no formato 10EC-0897.
func soundCodecs() -> [String] {
    services("IOHDACodecDevice").compactMap { s in
        defer { IOObjectRelease(s) }
        guard let n = (property(s, "IOHDACodecVendorID") as? NSNumber)?.uint32Value else { return nil }
        return String(format: "%04X-%04X", n >> 16, n & 0xFFFF)
    }
}

func appleHDAPresent() -> Bool {
    FileManager.default.fileExists(atPath: "/System/Library/Extensions/AppleHDA.kext")
}

struct Layout: Identifiable { let id: Int; let note: String }

let codecLayouts: [String: [Layout]] = {
    guard let data = try? Data(contentsOf: resources.appendingPathComponent("layouts.json")),
          let raw = try? JSONSerialization.jsonObject(with: data) as? [String: [[Any]]] else { return [:] }
    return raw.mapValues { rows in
        rows.compactMap { r in (r[0] as? Int).map { Layout(id: $0, note: r[1] as? String ?? "") } }
    }
}()

func codecName(_ code: String) -> String {
    let known = ["10EC-0900": "ALC1150", "10EC-1168": "ALC S1220A"]
    let makers = ["10EC": "Realtek", "14F1": "Conexant", "1013": "Cirrus Logic", "111D": "IDT",
                  "1106": "VIA", "11D4": "Analog Devices", "8384": "SigmaTel", "1102": "Creative"]
    let p = code.components(separatedBy: "-")
    let maker = makers[p[0]] ?? p[0]
    if let k = known[code] { return "\(maker) \(k)" }
    if p[0] == "10EC", let n = Int(p[1]) { return "\(maker) ALC\(n)" }
    return "\(maker) \(p[1])"
}

// MARK: - Backups

struct Backup: Identifiable, Codable {
    var id: String        // nome da pasta
    let uuid, place, what: String
    let date: Date
    let full: Bool        // EFI inteira ou só o config.plist
    var folder: URL { Backup.root.appendingPathComponent(id) }

    static var root: URL {
        if let t = testEnv["HBF_TEST_BACKUPS"] { return URL(fileURLWithPath: t) }
        return FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("Hackintosh Builder Free/Backups")
    }

    var usable: Bool {
        FileManager.default.fileExists(atPath: folder.appendingPathComponent(full ? "EFI" : "config.plist").path)
    }

    static func create(place: Place, what: String, full: Bool) throws -> Backup {
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd-HHmmss"
        var b = Backup(id: "EFI-backup-" + f.string(from: Date()), uuid: place.uuid,
                       place: place.name, what: what, date: Date(), full: full)
        if FileManager.default.fileExists(atPath: b.folder.path) { b.id += "-" + UUID().uuidString.prefix(4) }
        try FileManager.default.createDirectory(at: b.folder, withIntermediateDirectories: true)
        try JSONEncoder().encode(b).write(to: b.folder.appendingPathComponent("info.json"))
        return b
    }

    static func all() -> [Backup] {
        let dirs = (try? FileManager.default.contentsOfDirectory(at: root, includingPropertiesForKeys: nil)) ?? []
        return dirs.compactMap { d in
            guard let data = try? Data(contentsOf: d.appendingPathComponent("info.json")),
                  var b = try? JSONDecoder().decode(Backup.self, from: data) else { return nil }
            b.id = d.lastPathComponent
            return b.usable ? b : nil
        }.sorted { $0.date > $1.date }
    }
}
