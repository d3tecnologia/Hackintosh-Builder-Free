import AppKit
import SwiftUI

let accent = Color(red: 0.039, green: 0.447, blue: 0.91)
let ink = Color(red: 0.114, green: 0.114, blue: 0.122)
let soft = Color(red: 0.43, green: 0.43, blue: 0.45)
let line = Color(red: 0.89, green: 0.89, blue: 0.91)
let green = Color(red: 0.08, green: 0.42, blue: 0.18)
let amber = Color(red: 0.48, green: 0.32, blue: 0)
let red = Color(red: 0.63, green: 0.08, blue: 0.05)

struct ActionButton: ButtonStyle {
    var primary = false
    @Environment(\.isEnabled) var enabled
    func makeBody(configuration c: Configuration) -> some View {
        c.label.font(.system(size: 13, weight: primary ? .semibold : .regular))
            .padding(.horizontal, 16).padding(.vertical, 8)
            .foregroundColor(primary ? .white : (enabled ? ink : soft))
            .background(RoundedRectangle(cornerRadius: 8).fill(primary ? accent.opacity(enabled ? 1 : 0.35) : Color.white))
            .overlay(RoundedRectangle(cornerRadius: 8).stroke(primary ? Color.clear : Color(white: 0.82)))
            .opacity(c.isPressed ? 0.75 : 1)
    }
}

struct Banner: View {
    enum Kind { case ok, warn, error }
    let text: String
    var kind = Kind.warn
    var body: some View {
        let (bg, fg, icon): (Color, Color, String) = kind == .ok
            ? (Color(red: 0.91, green: 0.97, blue: 0.925), green, "checkmark.shield")
            : kind == .warn ? (Color(red: 1, green: 0.965, blue: 0.88), amber, "exclamationmark.triangle")
            : (Color(red: 0.99, green: 0.925, blue: 0.918), red, "xmark.octagon")
        HStack(alignment: .firstTextBaseline, spacing: 9) {
            Image(systemName: icon)
            Text(text).fixedSize(horizontal: false, vertical: true)
            Spacer(minLength: 0)
        }
        .font(.system(size: 13)).foregroundColor(fg)
        .padding(.horizontal, 14).padding(.vertical, 10)
        .background(RoundedRectangle(cornerRadius: 10).fill(bg))
    }
}

struct Card<Content: View>: View {
    var title: String?
    let content: Content
    init(_ title: String? = nil, @ViewBuilder content: () -> Content) { self.title = title; self.content = content() }
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if let t = title { Text(t.uppercased()).font(.system(size: 11, weight: .semibold)).foregroundColor(soft) }
            content
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 16).padding(.vertical, 12)
        .overlay(RoundedRectangle(cornerRadius: 12).stroke(line))
    }
}

struct Page<Content: View>: View {
    let title, subtitle: String
    let content: Content
    init(_ title: String, _ subtitle: String, @ViewBuilder content: () -> Content) {
        self.title = title; self.subtitle = subtitle; self.content = content()
    }
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(title).font(.system(size: 25, weight: .bold))
                    Text(subtitle).font(.system(size: 13)).foregroundColor(soft).fixedSize(horizontal: false, vertical: true)
                }
                content
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(28)
        }
    }
}

/// Lista de etapas + painel Ao vivo com os comandos de verdade.
struct JobView: View {
    @EnvironmentObject var m: Model
    let screen: Screen
    private let steps: [(String, String)] = [
        ("mount", "Abrir a partição EFI"), ("backup", "Guardar uma cópia do que existe"),
        ("copy", "Gravar"), ("verify", "Conferir tudo"),
    ]
    var body: some View {
        if m.jobScreen == screen {
            VStack(alignment: .leading, spacing: 12) {
                if m.running {
                    HStack(spacing: 10) {
                        ProgressView().scaleEffect(0.6).frame(width: 18, height: 18)
                        Text(L("Trabalhando. Não desligue o PC nem tire o pendrive.")).font(.system(size: 13, weight: .semibold))
                    }
                }
                if let r = m.result { Banner(text: r.text, kind: r.ok ? .ok : .error) }
                if !m.readOnly { stepList }
                live
            }
        }
    }
    private var stepList: some View {
        let order = steps.map { $0.0 }
        let now = m.step == "done" ? order.count : (order.firstIndex(of: m.step ?? "") ?? 0)
        return HStack(spacing: 16) {
            ForEach(0..<steps.count, id: \.self) { i in
                HStack(spacing: 5) {
                    Image(systemName: i < now ? "checkmark.circle.fill" : i == now ? "circle.dotted" : "circle")
                        .foregroundColor(i < now ? green : i == now ? accent : soft)
                    Text(L(steps[i].1)).font(.system(size: 12, weight: i == now ? .semibold : .regular))
                        .foregroundColor(i > now ? soft : ink)
                }
            }
        }
    }
    private var live: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(L("Ao vivo")).font(.system(size: 11)).foregroundColor(Color(white: 0.7))
            ScrollViewReader { proxy in
                ScrollView {
                    VStack(alignment: .leading, spacing: 3) {
                        ForEach(0..<m.log.count, id: \.self) { i in
                            Text(m.log[i]).foregroundColor(m.log[i].hasPrefix("[erro]") || m.log[i].hasPrefix("[!]")
                                ? Color(red: 0.98, green: 0.6, blue: 0.55) : Color(red: 0.59, green: 0.77, blue: 0.35)).id(i)
                        }
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
                .onChange(of: m.log.count) { n in proxy.scrollTo(n - 1, anchor: .bottom) }
            }
        }
        .font(.system(size: 11.5, design: .monospaced))
        .padding(12).frame(height: 150)
        .background(RoundedRectangle(cornerRadius: 8).fill(Color(red: 0.06, green: 0.08, blue: 0.07)))
    }
}

/// Escolha entre SSD e pendrive, e leitura da EFI do SSD (que pede a senha).
struct PlaceBar: View {
    @EnvironmentObject var m: Model
    let screen: Screen
    var body: some View {
        if m.places.isEmpty {
            if m.scanned { Banner(text: L("Não achei nenhuma EFI. Conecte o pendrive do Hackintosh e clique em Procurar de novo.")) }
            Button(L("Procurar de novo")) { m.scan() }.buttonStyle(ActionButton())
        } else if let p = m.place {
            HStack(spacing: 10) {
                Text(L("Mudar em:")).font(.system(size: 13, weight: .semibold))
                Picker("", selection: Binding(get: { p.part }, set: { m.chosen = $0 })) {
                    ForEach(m.places) { Text("\($0.title) — \($0.name)").tag($0.part) }
                }.labelsHidden().fixedSize().disabled(m.running)
                Spacer()
            }
            if let l = m.loaded[p.part] {
                if l.config == nil { Banner(text: L("Este disco ainda não tem o OpenCore. Use antes a etapa Copiar EFI para o SSD.")) }
            } else {
                HStack(spacing: 12) {
                    Button(L("Ler a EFI")) { m.readEFI(p, on: screen) }.buttonStyle(ActionButton(primary: true)).disabled(m.running)
                    Text(L("O macOS pede a sua senha. O app não vê nem guarda a senha.")).font(.system(size: 12)).foregroundColor(soft)
                }
            }
        }
    }
}

func open(_ url: String) { if let u = URL(string: url) { NSWorkspace.shared.open(u) } }

let restartNote = "Vale a partir da próxima vez que o PC iniciar por este disco."

// MARK: - Telas

struct DiagnosisPage: View {
    @EnvironmentObject var m: Model
    var body: some View {
        Page(L("Diagnóstico"), L("Veja como está o seu Hackintosh. Esta tela só lê, não muda nada.")) {
            if m.checks.isEmpty {
                HStack(spacing: 10) { ProgressView().scaleEffect(0.6); Text(L("Examinando…")).font(.system(size: 13)) }
            }
            VStack(spacing: 0) {
                ForEach(m.checks) { c in
                    HStack(alignment: .firstTextBaseline, spacing: 12) {
                        Image(systemName: c.level == .ok ? "checkmark.circle.fill" : c.level == .warn ? "exclamationmark.circle.fill" : "info.circle")
                            .foregroundColor(c.level == .ok ? green : c.level == .warn ? .orange : soft)
                        Text(c.name).font(.system(size: 13, weight: .semibold)).frame(width: 190, alignment: .leading)
                        Text(c.value).font(.system(size: 13)).fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 0)
                    }.padding(.horizontal, 14).padding(.vertical, 9)
                    if c.id != m.checks.last?.id { Divider() }
                }
            }.overlay(RoundedRectangle(cornerRadius: 12).stroke(m.checks.isEmpty ? .clear : line))
            HStack(spacing: 10) {
                Button(L("Examinar de novo")) { m.checks = []; m.diagnose() }.buttonStyle(ActionButton())
                Button(L("Copiar relatório")) {
                    NSPasteboard.general.clearContents()
                    NSPasteboard.general.setString(m.checks.map { "\($0.name): \($0.value)" }.joined(separator: "\n"), forType: .string)
                }.buttonStyle(ActionButton())
                Text(L("O relatório não leva o seu serial.")).font(.system(size: 12)).foregroundColor(soft)
            }.disabled(m.checks.isEmpty)
        }
    }
}

struct CopyPage: View {
    @EnvironmentObject var m: Model
    @State var manual: URL?
    @State var note: String?
    @State var from: String?
    var body: some View {
        let usb = m.usb.first { $0.part == from } ?? m.usb.first
        let source = manual ?? usb?.volume?.appendingPathComponent("EFI")
        Page(L("Copiar EFI para o SSD"), L("Depois disso, o PC inicia sem o pendrive.")) {
            HStack(spacing: 14) {
                box("externaldrive", manual == nil ? L("Pendrive") : L("Pasta escolhida"),
                    manual?.path ?? usb?.name ?? L("Não achei. Conecte o pendrive."))
                Image(systemName: "arrow.right").font(.system(size: 18)).foregroundColor(accent)
                box("internaldrive", L("SSD do macOS"), m.ssd?.name ?? L("Não achei a partição EFI."))
            }
            .padding(14).overlay(RoundedRectangle(cornerRadius: 12).stroke(line))
            if m.usb.count > 1 && manual == nil {
                HStack(spacing: 10) {
                    Text(L("Achei mais de uma EFI. Copiar de:")).font(.system(size: 13, weight: .semibold))
                    Picker("", selection: Binding(get: { usb?.part ?? "" }, set: { from = $0 })) {
                        ForEach(m.usb) { Text($0.name).tag($0.part) }
                    }.labelsHidden().fixedSize().disabled(m.running)
                }
            }
            if usb?.legacy == true && manual == nil {
                Banner(text: L("Este pendrive é do modo PC antigo (BIOS legacy). Esse modo precisa de outro tipo de gravação, que o app ainda não faz. Continue iniciando pelo pendrive."))
            } else {
                Banner(text: L("O app guarda uma cópia da EFI atual antes de mudar. A pasta do Windows não é alterada."), kind: .ok)
            }
            if let n = note { Banner(text: n, kind: .error) }
            HStack(spacing: 10) {
                Button(L("Copiar para o SSD")) { ask(source!) }.buttonStyle(ActionButton(primary: true))
                    .disabled(source == nil || m.ssd == nil || (usb?.legacy == true && manual == nil))
                Button(L("Escolher outra pasta EFI")) { pick() }.buttonStyle(ActionButton())
                Button(L("Procurar de novo")) { manual = nil; note = nil; m.scan() }.buttonStyle(ActionButton())
            }.disabled(m.running)
            JobView(screen: .copy)
            Card(L("Depois de copiar")) {
                Text(L("1. Desligue o PC e tire o pendrive.")).font(.system(size: 13))
                Text(L("2. Na BIOS, deixe o SSD do macOS como primeiro na ordem de boot.")).font(.system(size: 13))
                Text(L("3. Guarde o pendrive como está. Se algo der errado, inicie por ele e use Desfazer mudanças.")).font(.system(size: 13))
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }
    private func box(_ icon: String, _ a: String, _ b: String) -> some View {
        HStack(spacing: 10) {
            Image(systemName: icon).font(.system(size: 21))
            VStack(alignment: .leading, spacing: 2) {
                Text(a).font(.system(size: 13, weight: .semibold))
                Text(b).font(.system(size: 12)).foregroundColor(soft).lineLimit(2)
            }
            Spacer(minLength: 0)
        }.frame(maxWidth: .infinity)
    }
    private func pick() {
        let p = NSOpenPanel()
        p.canChooseDirectories = true; p.canChooseFiles = false
        p.message = L("Escolha a pasta EFI, que tem dentro as pastas BOOT e OC.")
        guard p.runModal() == .OK, let u = p.url else { return }
        let efi = isOpenCore(u) ? u : u.appendingPathComponent("EFI")
        if isOpenCore(efi) { manual = efi; note = nil } else { note = L("Esta pasta não é uma EFI do OpenCore. Escolha a que tem BOOT e OC dentro.") }
    }
    private func ask(_ source: URL) {
        guard let ssd = m.ssd else { return }
        m.confirm = Confirm(title: L("Copiar a EFI para o SSD?"), changes: [
            L("De: {}.", source.path),
            L("Para: {}, partição {}.", ssd.name, ssd.part),
            L("Troca só as pastas EFI/BOOT e EFI/OC."),
            L("Guarda antes uma cópia completa da EFI atual."),
        ], warning: nil, button: L("Sim, copiar")) { m.installEFI(from: source, to: ssd) }
    }
}

struct SerialPage: View {
    @EnvironmentObject var m: Model
    @State var new: Identity?
    @State var error: String?
    @State var cloud = false
    var body: some View {
        Page(L("Serial novo"), L("Cria uma identidade de Mac só para este PC. Faça isto antes de entrar no iCloud.")) {
            Banner(text: cloud
                ? L("Você já entrou no iCloud neste Mac. Trocar o serial agora pode pedir login de novo ou bloquear o iMessage. O melhor é sair do iCloud antes.")
                : L("Crie um serial novo se a sua EFI veio de outra pessoa ou foi usada em outro PC. A EFI feita neste app já vem com um serial próprio."),
                kind: cloud ? .error : .warn)
            PlaceBar(screen: .serial)
            if let c = m.config, let p = m.place {
                Card(L("Identidade atual")) {
                    row(L("Modelo"), c.model ?? "?"); row(L("Serial"), c.serial ?? "?")
                }
                HStack(spacing: 10) {
                    Button(L("Gerar serial novo")) {
                        do { new = try newIdentity(model: c.model ?? ""); error = nil } catch let e as AppError { error = e.text } catch {}
                    }.buttonStyle(ActionButton(primary: new == nil)).disabled(m.running)
                }
                if let e = error { Banner(text: e, kind: .error) }
                if let n = new, n.model == c.model, n.serial != c.serial {
                    Card(L("Identidade nova")) {
                        row(L("Serial"), n.serial); row("MLB", n.mlb); row("UUID", n.uuid)
                        Text(L("Confira na Apple: o certo é a página dizer que não reconhece o serial. Se aparecer um Mac de verdade, gere outro."))
                            .font(.system(size: 12)).foregroundColor(soft).fixedSize(horizontal: false, vertical: true)
                        HStack(spacing: 10) {
                            Button(L("Copiar serial e abrir a Apple")) {
                                NSPasteboard.general.clearContents()
                                NSPasteboard.general.setString(n.serial, forType: .string)
                                open("https://checkcoverage.apple.com")
                            }.buttonStyle(ActionButton())
                            Button(L("Usar este serial")) { ask(n, p) }.buttonStyle(ActionButton(primary: true))
                        }.disabled(m.running)
                    }
                }
            }
            JobView(screen: .serial)
        }.onAppear { offMain { let s = signedInToICloud(); onMain { cloud = s } } }
    }
    private func row(_ a: String, _ b: String) -> some View {
        HStack { Text(a).foregroundColor(soft).frame(width: 70, alignment: .leading); Text(b).font(.system(size: 13, design: .monospaced)) }
            .font(.system(size: 13))
    }
    private func ask(_ n: Identity, _ p: Place) {
        m.confirm = Confirm(title: L("Usar este serial?"), changes: [
            L("Muda no config.plist: serial, MLB, UUID e ROM."),
            L("Disco: {}, partição {}.", p.name, p.part),
            L("Guarda antes uma cópia do config.plist."),
        ], warning: cloud ? L("Você está no iCloud. Saia antes para evitar bloqueio da conta.") : nil, button: L("Sim, trocar")) {
            m.change(p, screen: .serial, what: "serial", done: L("Serial trocado.") + " " + L(restartNote)) { try $0.setIdentity(n) }
        }
    }
}

struct SoundPage: View {
    @EnvironmentObject var m: Model
    @State var codec = testEnv["HBF_TEST_CODEC"] ?? ""
    @State var found = ""
    @State var pick: Int?
    var body: some View {
        Page(L("Som"), L("Se o som não sai, teste outro layout. Troque um por vez e reinicie para ouvir.")) {
            if !appleHDAPresent() {
                Banner(text: L("Este macOS não traz mais o driver de som AppleHDA. Trocar o layout só ajuda depois de devolver esse driver com um patch da comunidade (OCLP)."))
            }
            PlaceBar(screen: .sound)
            if let c = m.config, let p = m.place {
                HStack(spacing: 10) {
                    Text(L("Chip de som:")).font(.system(size: 13, weight: .semibold))
                    Picker("", selection: $codec) {
                        Text(L("Escolha o chip")).tag("")
                        ForEach(codecLayouts.keys.sorted { codecName($0) < codecName($1) }, id: \.self) {
                            Text("\(codecName($0)) (\($0))").tag($0)
                        }
                    }.labelsHidden().fixedSize()
                    Text(found.isEmpty ? L("Não detectei. O nome está no site da sua placa-mãe.") : L("Detectado"))
                        .font(.system(size: 12)).foregroundColor(soft)
                }
                if let list = codecLayouts[codec] {
                    VStack(spacing: 0) {
                        ScrollView {
                            VStack(spacing: 0) {
                                ForEach(list) { l in
                                    Button { pick = l.id } label: {
                                        HStack(spacing: 10) {
                                            Image(systemName: (pick ?? c.alcid) == l.id ? "largecircle.fill.circle" : "circle").foregroundColor(accent)
                                            Text("\(l.id)").font(.system(size: 13, weight: .semibold)).frame(width: 34, alignment: .leading)
                                            Text(l.note).font(.system(size: 12)).foregroundColor(soft).lineLimit(1)
                                            Spacer()
                                            if c.alcid == l.id { Text(L("em uso")).font(.system(size: 11)).foregroundColor(green) }
                                        }.padding(.horizontal, 14).padding(.vertical, 7).contentShape(Rectangle())
                                    }.buttonStyle(PlainButtonStyle())
                                }
                            }
                        }.frame(height: min(CGFloat(list.count) * 31, 230))
                    }.overlay(RoundedRectangle(cornerRadius: 12).stroke(line))
                    Button(L("Usar este layout")) { ask(pick!, p) }.buttonStyle(ActionButton(primary: true))
                        .disabled(m.running || pick == nil || pick == c.alcid)
                }
            }
            JobView(screen: .sound)
        }.onAppear {
            guard codec.isEmpty else { return }
            offMain { let f = soundCodecs().first { codecLayouts[$0] != nil } ?? ""; onMain { found = f; if codec.isEmpty { codec = f } } }
        }
    }
    private func ask(_ id: Int, _ p: Place) {
        m.confirm = Confirm(title: L("Usar o layout {}?", "\(id)"), changes: [
            L("Muda no config.plist: alcid={}.", "\(id)"),
            L("Disco: {}, partição {}.", p.name, p.part),
            L("Guarda antes uma cópia do config.plist."),
        ], warning: nil, button: L("Sim, trocar")) {
            m.change(p, screen: .sound, what: "sound", done: L("Layout trocado. Reinicie para ouvir.")) { try $0.setAlcid(id) }
        }
    }
}

struct UnlockPage: View {
    @EnvironmentObject var m: Model
    @State var app: BlockedApp?
    @State var hover = false
    @State var message: (Bool, String)?
    @State var gate = true
    var body: some View {
        Page(L("Liberar app bloqueado"), L("Para quando o macOS diz que não pode abrir um app. Libera só o app que você escolher.")) {
            Button { pickApp() } label: {
                VStack(spacing: 8) {
                    Image(systemName: "square.and.arrow.down").font(.system(size: 26)).foregroundColor(accent)
                    Text(L("Arraste o app para cá ou clique para escolher")).font(.system(size: 14, weight: .semibold))
                }
                .frame(maxWidth: .infinity).frame(height: 120).contentShape(Rectangle())
                .background(RoundedRectangle(cornerRadius: 14).fill(hover ? accent.opacity(0.07) : Color(white: 0.98)))
                .overlay(RoundedRectangle(cornerRadius: 14).stroke(hover ? accent : Color(white: 0.78), style: StrokeStyle(lineWidth: 2, dash: [6])))
            }
            .buttonStyle(PlainButtonStyle())
            .onDrop(of: ["public.file-url"], isTargeted: $hover) { items in
                _ = items.first?.loadObject(ofClass: URL.self) { u, _ in if let u = u { load(u) } }
                return true
            }
            if let a = app {
                Card {
                    HStack(spacing: 12) {
                        Image(nsImage: NSWorkspace.shared.icon(forFile: a.url.path)).resizable().frame(width: 40, height: 40)
                        VStack(alignment: .leading, spacing: 2) {
                            Text(a.url.lastPathComponent).font(.system(size: 14, weight: .semibold))
                            Text(trustText(a)).font(.system(size: 12)).foregroundColor(soft).fixedSize(horizontal: false, vertical: true)
                        }
                        Spacer()
                        if a.blocked && a.trust != .revoked {
                            Button(L("Liberar este app")) { ask(a) }.buttonStyle(ActionButton(primary: true))
                        }
                    }
                }
                if a.trust == .revoked { Banner(text: L("A Apple cancelou a assinatura deste app, o que costuma indicar vírus. Por segurança, não vou liberar."), kind: .error) }
                else if !a.blocked && message == nil { Banner(text: L("Este app não está bloqueado. Pode abrir."), kind: .ok) }
            }
            if let r = message { Banner(text: r.1, kind: r.0 ? .ok : .error) }
            Card(L("Proteção geral do Mac")) {
                HStack {
                    Text(gate ? L("Ligada. Liberar um app aqui não desliga a proteção dos outros.")
                              : L("Desligada: o macOS não avisa sobre nenhum app. O mais seguro é ligar de novo nos Ajustes."))
                        .font(.system(size: 13)).fixedSize(horizontal: false, vertical: true)
                    Spacer()
                    Button(L("Abrir Ajustes")) { open("x-apple.systempreferences:com.apple.preference.security?General") }.buttonStyle(ActionButton())
                }
            }
        }.onAppear { offMain { let g = gatekeeperOn(); onMain { gate = g } } }
    }
    private func trustText(_ a: BlockedApp) -> String {
        switch a.trust {
        case .apple: return L("Verificado pela Apple.") + (a.signer.isEmpty ? "" : " " + a.signer)
        case .identified: return L("Assinado, mas sem a verificação da Apple.") + " " + a.signer
        case .unsigned: return L("Sem assinatura. Não dá para saber quem fez.")
        case .broken: return L("A assinatura não confere: o app foi alterado ou baixou incompleto. Baixe de novo antes de liberar.")
        case .revoked: return L("Assinatura cancelada pela Apple.")
        }
    }
    private func pickApp() {
        let p = NSOpenPanel()
        p.allowedFileTypes = ["app", "pkg", "command"]
        p.directoryURL = FileManager.default.urls(for: .downloadsDirectory, in: .userDomainMask).first
        if p.runModal() == .OK, let u = p.url { load(u) }
    }
    private func load(_ u: URL) {
        offMain {
            let good = ["app", "pkg", "command"].contains(u.pathExtension.lowercased())
            let a = good ? BlockedApp(u) : nil
            onMain { app = a; message = good ? nil : (false, L("Escolha um arquivo .app, .pkg ou .command.")) }
        }
    }
    private func ask(_ a: BlockedApp) {
        m.confirm = Confirm(title: L("Liberar {}?", a.url.lastPathComponent), changes: [
            L("Tira o bloqueio só deste app."),
            L("O resto do Mac continua como está."),
        ], warning: L("Só libere se você baixou do site oficial de quem fez."), button: L("Sim, liberar")) {
            offMain {
                let err = a.unlock()
                onMain {
                    message = err.map { (false, $0) } ?? (true, L("Liberado. Pode abrir o app."))
                    offMain { let n = BlockedApp(a.url); onMain { app = n } }
                }
            }
        }
    }
}

struct DriversPage: View {
    @State var found: [(String, String, String)]?
    var body: some View {
        Page(L("Drivers de teste"), L("Peças que hoje funcionam com drivers feitos por voluntários.")) {
            Banner(text: L("Estes drivers não são da Apple nem do fabricante e ainda podem falhar. Copie antes a EFI para o SSD e guarde o pendrive."))
            if let f = found {
                if f.isEmpty { Banner(text: L("Nenhuma peça deste PC precisa de driver de teste."), kind: .ok) }
                ForEach(0..<f.count, id: \.self) { i in
                    Card {
                        HStack {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(f[i].0).font(.system(size: 14, weight: .semibold))
                                Text(f[i].1).font(.system(size: 12)).foregroundColor(soft).fixedSize(horizontal: false, vertical: true)
                            }
                            Spacer()
                            Button(L("Abrir a página do driver")) { open(f[i].2) }.buttonStyle(ActionButton())
                        }
                    }
                }
            }
            Text(L("Por enquanto o app só mostra o caminho. A instalação com um clique vem numa próxima versão."))
                .font(.system(size: 12)).foregroundColor(soft)
        }.onAppear {
            offMain {
                var out: [(String, String, String)] = []
                let pci = pciDevices()
                // Mesmas famílias do app do Windows: Turing em diante.
                if let g = pci.first(where: { $0.vendor == 0x10DE && $0.cls == 0x03 && $0.device >= 0x1E00 }) {
                    out.append((L("Placa de vídeo NVIDIA"), L("Código {}. A partir do Sequoia.", String(format: "10DE-%04X", g.device)),
                                "https://github.com/HighDelay/nvidia-macos-driver-nvk"))
                }
                if pci.contains(where: { $0.vendor == 0x8086 && $0.device == 0x272B }) {
                    out.append(("Intel Wi-Fi 7 BE200", L("Só no Sequoia e no Tahoe."), "https://github.com/Ersiter/Eric-AirportItlwm"))
                }
                onMain { found = out }
            }
        }
    }
}

struct BootPage: View {
    @EnvironmentObject var m: Model
    var body: some View {
        Page(L("Inicialização limpa"), L("Tira o texto que passa na tela ao ligar. Fica só a maçã, como num Mac.")) {
            Banner(text: L("Deixe esta etapa por último. Se o PC travar ao ligar, aquele texto mostra o motivo."))
            PlaceBar(screen: .boot)
            if let c = m.config, let p = m.place {
                Card {
                    HStack {
                        VStack(alignment: .leading, spacing: 3) {
                            Text(c.verbose ? L("O texto está ligado") : L("O texto está desligado")).font(.system(size: 14, weight: .semibold))
                            Text(L(restartNote)).font(.system(size: 12)).foregroundColor(soft)
                        }
                        Spacer()
                        Button(c.verbose ? L("Tirar o texto") : L("Mostrar o texto de novo")) { ask(!c.verbose, p) }
                            .buttonStyle(ActionButton(primary: c.verbose)).disabled(m.running)
                    }
                }
            }
            JobView(screen: .boot)
        }
    }
    private func ask(_ on: Bool, _ p: Place) {
        m.confirm = Confirm(title: on ? L("Mostrar o texto ao ligar?") : L("Tirar o texto ao ligar?"), changes: [
            on ? L("Põe a opção -v no config.plist.") : L("Tira a opção -v do config.plist."),
            L("Disco: {}, partição {}.", p.name, p.part),
            L("Guarda antes uma cópia do config.plist."),
        ], warning: nil, button: L("Sim, mudar")) {
            m.change(p, screen: .boot, what: "boot", done: L("Feito.") + " " + L(restartNote)) { try $0.setVerbose(on) }
        }
    }
}

struct UndoPage: View {
    @EnvironmentObject var m: Model
    static func what(_ k: String) -> String {
        switch k {
        case "copy": return L("Antes de copiar a EFI")
        case "serial": return L("Antes de trocar o serial")
        case "sound": return L("Antes de trocar o som")
        case "boot": return L("Antes de mudar a inicialização")
        default: return L("Antes de desfazer")
        }
    }
    static func when(_ d: Date) -> String {
        let f = DateFormatter()
        f.locale = Locale(identifier: Lang.code == "en" ? "en_US" : "pt_BR")
        f.dateStyle = .medium; f.timeStyle = .short
        return f.string(from: d)
    }
    var body: some View {
        Page(L("Desfazer mudanças"), L("Cada mudança guarda antes uma cópia. Escolha para qual momento voltar.")) {
            if m.backups.isEmpty { Banner(text: L("Nenhuma mudança foi feita ainda."), kind: .ok) }
            ForEach(m.backups) { row($0) }
            JobView(screen: .undo)
            if !m.backups.isEmpty {
                Button(L("Mostrar as cópias no Finder")) { NSWorkspace.shared.open(Backup.root) }.buttonStyle(ActionButton())
            }
        }
    }
    private func row(_ b: Backup) -> some View {
        let target = b.uuid.isEmpty ? nil : m.places.first { $0.uuid == b.uuid }
        return Card {
            HStack {
                VStack(alignment: .leading, spacing: 3) {
                    Text(UndoPage.what(b.what)).font(.system(size: 14, weight: .semibold))
                    Text(UndoPage.when(b.date) + " · " + b.place).font(.system(size: 12)).foregroundColor(soft)
                }
                Spacer()
                if let t = target {
                    Button(L("Voltar para cá")) { ask(b, t) }.buttonStyle(ActionButton()).disabled(m.running)
                } else {
                    Text(L("Disco não conectado")).font(.system(size: 12)).foregroundColor(soft)
                }
            }
        }
    }
    private func ask(_ b: Backup, _ p: Place) {
        let noOC = b.full && !FileManager.default.fileExists(atPath: b.folder.appendingPathComponent("EFI/OC/OpenCore.efi").path)
        m.confirm = Confirm(title: L("Voltar para esta cópia?"), changes: [
            UndoPage.what(b.what) + ", " + UndoPage.when(b.date) + ".",
            b.full ? L("Troca só as pastas EFI/BOOT e EFI/OC.") : L("Troca só o config.plist."),
            L("Disco: {}, partição {}.", p.name, p.part),
        ], warning: noOC ? L("Naquele momento o disco não tinha o OpenCore. Depois disso, o macOS só inicia com o pendrive.") : nil,
           button: L("Sim, voltar")) { m.restore(b, to: p) }
    }
}

// MARK: - Janela

struct ConfirmBox: View {
    @EnvironmentObject var m: Model
    let c: Confirm
    var body: some View {
        ZStack {
            Color.black.opacity(0.35)
            VStack(alignment: .leading, spacing: 14) {
                Text(c.title).font(.system(size: 18, weight: .bold)).fixedSize(horizontal: false, vertical: true)
                VStack(alignment: .leading, spacing: 7) {
                    ForEach(c.changes, id: \.self) { t in
                        HStack(alignment: .firstTextBaseline, spacing: 8) {
                            Image(systemName: "checkmark").foregroundColor(accent)
                            Text(t).fixedSize(horizontal: false, vertical: true)
                        }.font(.system(size: 13))
                    }
                }
                if let w = c.warning { Banner(text: w) }
                HStack(spacing: 10) {
                    Spacer()
                    Button(L("Cancelar")) { m.confirm = nil }.buttonStyle(ActionButton()).keyboardShortcut(.cancelAction)
                    Button(c.button) { m.confirm = nil; c.action() }.buttonStyle(ActionButton(primary: true))
                }
            }
            .padding(22).frame(width: 440)
            .background(RoundedRectangle(cornerRadius: 14).fill(Color.white))
        }
    }
}

struct Root: View {
    @EnvironmentObject var m: Model
    var body: some View {
        ZStack {
            HStack(spacing: 0) {
                sidebar
                line.frame(width: 1)
                page.frame(maxWidth: .infinity, maxHeight: .infinity).background(Color.white)
            }
            if let c = m.confirm { ConfirmBox(c: c) }
        }
        .foregroundColor(ink)
        .frame(minWidth: 980, minHeight: 660)
        .onAppear { m.scan(); m.diagnose() }
    }
    @ViewBuilder private var page: some View {
        switch m.screen {
        case .diagnosis: DiagnosisPage()
        case .copy: CopyPage()
        case .serial: SerialPage()
        case .sound: SoundPage()
        case .unlock: UnlockPage()
        case .drivers: DriversPage()
        case .boot: BootPage()
        case .undo: UndoPage()
        }
    }
    private var sidebar: some View {
        VStack(alignment: .leading, spacing: 3) {
            Text("Hackintosh Builder Free").font(.system(size: 16, weight: .semibold)).padding(.horizontal, 10)
            Text(L("Pós-instalação · por d3tecnologia")).font(.system(size: 11)).foregroundColor(soft).padding(.horizontal, 10).padding(.bottom, 14)
            ForEach(Screen.allCases) { s in
                if s == .undo { Spacer() }
                Button { m.screen = s } label: {
                    HStack(spacing: 10) {
                        Image(systemName: s.icon).frame(width: 18)
                        Text(s.title).font(.system(size: 13)); Spacer(minLength: 0)
                    }
                    .padding(.horizontal, 10).padding(.vertical, 9).contentShape(Rectangle())
                    .foregroundColor(m.screen == s ? .white : ink)
                    .background(RoundedRectangle(cornerRadius: 8).fill(m.screen == s ? accent : Color.clear))
                }.buttonStyle(PlainButtonStyle()).disabled(m.running && m.screen != s)
            }
            Picker("", selection: Binding(get: { m.lang }, set: { m.setLang($0) })) {
                Text("Português").tag("pt"); Text("English").tag("en")
            }.labelsHidden().disabled(m.running).padding(.top, 8)
        }
        .padding(14).frame(width: 235).background(Color(red: 0.96, green: 0.96, blue: 0.97))
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    var model: Model?
    func applicationDidFinishLaunching(_ n: Notification) { NSApp.appearance = NSAppearance(named: .aqua) }
    func applicationShouldTerminateAfterLastWindowClosed(_ s: NSApplication) -> Bool { !(model?.running ?? false) }
    func applicationShouldTerminate(_ s: NSApplication) -> NSApplication.TerminateReply {
        guard model?.running == true else { return .terminateNow }
        let a = NSAlert()
        a.messageText = L("Espere a tarefa terminar para fechar o app.")
        a.runModal()
        return .terminateCancel
    }
}

struct MainApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) var delegate
    @StateObject var model = Model()
    var body: some Scene {
        WindowGroup("Hackintosh Builder Free") {
            Root().environmentObject(model).onAppear { delegate.model = model }
        }
    }
}
