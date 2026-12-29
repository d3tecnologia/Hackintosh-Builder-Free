import AppKit
import SwiftUI

// Só na compilação de teste (build.sh ... debug). Uso: HackintoshBuilderFree PASTA
// Variáveis: HBF_TEST_DISK (disco virtual), HBF_TEST_BACKUPS, HBF_TEST_EFI, HBF_TEST_LANG.

func spin(_ seconds: Double, until: () -> Bool = { false }) {
    let end = Date().addingTimeInterval(seconds)
    while Date() < end && !until() { RunLoop.main.run(until: Date().addingTimeInterval(0.05)) }
}

func runTests(_ out: String) {
    var fails = 0
    func check(_ name: String, _ ok: Bool) { print(ok ? "  ok    \(name)" : "  FALHA \(name)"); if !ok { fails += 1 } }
    setvbuf(stdout, nil, _IONBF, 0)
    Lang.code = testEnv["HBF_TEST_LANG"] ?? "pt"
    let app = NSApplication.shared
    app.setActivationPolicy(.accessory)
    app.appearance = NSAppearance(named: .aqua)
    let efi = URL(fileURLWithPath: testEnv["HBF_TEST_EFI"]!)
    let m = Model()
    let w = NSWindow(contentRect: NSRect(x: -4000, y: -4000, width: 1060, height: 760), styleMask: [.borderless], backing: .buffered, defer: false)
    let host = NSHostingView(rootView: Root().environmentObject(m))
    w.contentView = host
    w.orderBack(nil)
    func snap(_ name: String) {
        spin(0.5)
        let rep = host.bitmapImageRepForCachingDisplay(in: host.bounds)!
        host.cacheDisplay(in: host.bounds, to: rep)
        try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out + "/\(name).png"))
    }
    func finish() { spin(40) { !m.running }; if let r = m.result { print("        " + r.text) } }

    spin(20) { m.scanned && !m.checks.isEmpty }
    check("achou a EFI do disco virtual", m.ssd != nil)
    snap("1-diagnostico")
    guard let ssd = m.ssd else { exit(1) }
    m.chosen = ssd.part

    m.screen = .copy; snap("2-copiar")
    m.confirm = Confirm(title: L("Copiar a EFI para o SSD?"), changes: [L("Disco: {}, partição {}.", ssd.name, ssd.part),
        L("Troca só as pastas EFI/BOOT e EFI/OC."), L("Guarda antes uma cópia completa da EFI atual.")], button: L("Sim, copiar")) {}
    snap("2-copiar-confirma"); m.confirm = nil
    m.installEFI(from: efi, to: ssd); finish()
    check("instalou a EFI", m.result?.ok == true); snap("2-copiar-pronto")

    m.loaded[ssd.part] = nil
    m.screen = .serial; m.readEFI(ssd, on: .serial); finish()
    check("leu o config do SSD", m.config != nil); snap("3-serial")
    let before = m.config!
    let id = try! newIdentity(model: before.model!)
    check("gerou serial diferente", id.serial != before.serial && id.rom.count == 6)
    m.change(ssd, screen: .serial, what: "serial", done: "ok") { try $0.setIdentity(id) }; finish()
    check("trocou o serial", m.result?.ok == true && m.config?.serial == id.serial)

    m.screen = .sound; m.change(ssd, screen: .sound, what: "sound", done: "ok") { try $0.setAlcid(99) }; finish()
    check("trocou o som", m.config?.alcid == 99 && m.config?.bootArgs.filter { $0.hasPrefix("alcid") }.count == 1); snap("4-som")
    m.screen = .boot; m.change(ssd, screen: .boot, what: "boot", done: "ok") { try $0.setVerbose(!before.verbose) }; finish()
    check("mudou o verbose", m.config?.verbose == !before.verbose)
    let deletes = m.config?.value(["NVRAM", "Delete", Config.bootGUID]) as? [String] ?? []
    check("boot-args antigo é apagado", deletes.contains("boot-args")); snap("7-inicio")
    try! m.config!.encoded().write(to: URL(fileURLWithPath: out + "/config-final.plist"))

    var vault = before
    try! vault.set(["Misc", "Security", "Vault"], "Secure")
    check("recusa EFI com Vault", (try? vault.encoded()) == nil)

    m.screen = .undo; snap("8-desfazer")
    check("guardou 4 cópias", m.backups.count == 4)
    if let b = m.backups.first(where: { $0.what == "serial" }) {
        m.restore(b, to: ssd); finish()
        m.readEFI(ssd, on: .undo); finish()
        check("desfez até o serial antigo", m.config?.sha == before.sha)
    }

    // App bloqueado: cópia falsa marcada como baixada da internet
    let fake = URL(fileURLWithPath: out + "/Teste.app")
    try? FileManager.default.removeItem(at: fake)
    try! FileManager.default.createDirectory(at: fake.appendingPathComponent("Contents/MacOS"), withIntermediateDirectories: true)
    try! "#!/bin/sh\n".write(to: fake.appendingPathComponent("Contents/MacOS/Teste"), atomically: true, encoding: .utf8)
    run("/usr/bin/xattr", ["-w", "com.apple.quarantine", "0081;0;Teste;", fake.path])
    let b = BlockedApp(fake)
    check("vê que está bloqueado e sem assinatura", b.blocked && b.trust == .unsigned)
    check("liberou", b.unlock() == nil && !BlockedApp.isBlocked(fake))
    check("reconhece app da Apple", BlockedApp(URL(fileURLWithPath: "/System/Applications/Calculator.app")).trust == .apple)
    m.screen = .unlock; snap("5-liberar")
    m.screen = .drivers; spin(1); snap("6-drivers")
    print(fails == 0 ? "TUDO CERTO" : "\(fails) FALHA(S)")
    exit(fails == 0 ? 0 : 1)
}
