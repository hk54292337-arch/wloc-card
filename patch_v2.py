from pathlib import Path

p = Path("WLCardGate.swift")
s = p.read_text(encoding="utf-8")

def replace_once(old, new):
    global s
    assert old in s, f"missing anchor: {old[:80]}"
    s = s.replace(old, new, 1)

replace_once(
    'private let kClockKey = "wlcg.clockOffset"\n',
    'private let kClockKey = "wlcg.clockOffset"\nprivate let kTrialStartKey = "wlcg.trialStart"\nprivate let kTrialDuration: TimeInterval = 300\n'
)
replace_once(
    '    private let activateButton = UIButton(type: .system)\n',
    '    private let activateButton = UIButton(type: .system)\n    private let trialButton = UIButton(type: .system)\n    private var trialAvailable = false\n'
)
replace_once(
    '        activateButton.addTarget(self, action: #selector(submitTapped), for: .touchUpInside)\n',
    '''        activateButton.addTarget(self, action: #selector(submitTapped), for: .touchUpInside)

        trialButton.setTitle("免费体验 5 分钟", for: .normal)
        trialButton.titleLabel?.font = .systemFont(ofSize: 16, weight: .medium)
        trialButton.setTitleColor(.systemBlue, for: .normal)
        trialButton.heightAnchor.constraint(equalToConstant: 44).isActive = true
        trialButton.addTarget(self, action: #selector(trialTapped), for: .touchUpInside)
'''
)
replace_once(
    '        stack.addArrangedSubview(activateButton)\n',
    '        stack.addArrangedSubview(activateButton)\n        stack.addArrangedSubview(trialButton)\n'
)
start = s.index('    func update(status: String, busy: Bool) {')
end = s.index('    @objc private func submitTapped() {')
new_update = '''    func update(status: String, busy: Bool, trialAvailable: Bool? = nil) {
        self.busy = busy
        if let available = trialAvailable {
            self.trialAvailable = available
        }
        statusLabel.text = status
        statusLabel.textColor = busy ? .secondaryLabel : .systemOrange
        if busy {
            spinner.startAnimating()
            activateButton.isEnabled = false
            activateButton.alpha = 0.55
            codeField.isEnabled = false
            activateButton.setTitle("正在验证…", for: .normal)
            trialButton.isEnabled = false
            trialButton.alpha = 0.4
            trialButton.isHidden = !self.trialAvailable
        } else {
            spinner.stopAnimating()
            activateButton.isEnabled = true
            activateButton.alpha = 1
            codeField.isEnabled = true
            activateButton.setTitle("激活", for: .normal)
            trialButton.isEnabled = self.trialAvailable
            trialButton.alpha = self.trialAvailable ? 1 : 0.4
            trialButton.isHidden = !self.trialAvailable
        }
    }

    @objc private func trialTapped() {
        WLCardGate.shared.startTrial()
    }

'''
s = s[:start] + new_update + s[end:]
replace_once(
    '    private var gateVisible = false\n    private var busy = false\n\n    private init() {}',
    '    private var gateVisible = false\n    private var busy = false\n    private var trialTimer: DispatchWorkItem?\n\n    private init() {}'
)
start = s.index('    private func performInitialCheckIfNeeded() {')
end = s.index('    private func currentScene() -> UIWindowScene? {')
new_check = '''    private func performInitialCheckIfNeeded() {
        guard !didInitialCheck else { return }
        guard currentScene() != nil else { return }
        didInitialCheck = true
        if let token = KC.read(kTokenKey), !token.isEmpty {
            showGate(status: "正在验证授权…", busy: true)
            verify(token: token, initial: true)
            return
        }
        if let remaining = trialRemaining() {
            if remaining > 0 {
                hideGate()
                scheduleTrialExpiry(after: remaining)
            } else {
                showGate(status: "免费体验已结束，请输入卡密激活", busy: false, trialAvailable: false)
            }
            return
        }
        showGate(status: "请输入卡密激活，或点击下方免费体验 5 分钟", busy: false, trialAvailable: true)
    }

    private func silentVerifyIfNeeded() {
        if let token = KC.read(kTokenKey), !token.isEmpty {
            verify(token: token, initial: false)
            return
        }
        if let remaining = trialRemaining() {
            if remaining > 0 {
                hideGate()
                scheduleTrialExpiry(after: remaining)
            } else {
                showGate(status: "免费体验已结束，请输入卡密激活", busy: false, trialAvailable: false)
            }
            return
        }
        showGate(status: "请输入卡密激活，或点击下方免费体验 5 分钟", busy: false, trialAvailable: true)
    }

    func startTrial() {
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            if self.trialRemaining() == nil {
                KC.save(String(Date().timeIntervalSince1970), key: kTrialStartKey)
            }
            guard let remaining = self.trialRemaining(), remaining > 0 else {
                self.showGate(status: "免费体验已结束，请输入卡密激活", busy: false, trialAvailable: false)
                return
            }
            self.hideGate()
            self.scheduleTrialExpiry(after: remaining)
        }
    }

    private func trialRemaining() -> TimeInterval? {
        guard let startText = KC.read(kTrialStartKey), let start = Double(startText) else { return nil }
        return max(0, kTrialDuration - (Date().timeIntervalSince1970 - start))
    }

    private func scheduleTrialExpiry(after seconds: TimeInterval) {
        trialTimer?.cancel()
        let work = DispatchWorkItem { [weak self] in
            guard let self = self else { return }
            if let token = KC.read(kTokenKey), !token.isEmpty { return }
            if let remaining = self.trialRemaining(), remaining > 0 {
                self.scheduleTrialExpiry(after: remaining)
                return
            }
            self.showGate(status: "免费体验已结束，请输入卡密激活", busy: false, trialAvailable: false)
        }
        trialTimer = work
        DispatchQueue.main.asyncAfter(deadline: .now() + max(0.1, seconds), execute: work)
    }

'''
s = s[:start] + new_check + s[end:]
replace_once(
    '''    private func showGate(status: String, busy: Bool) {
        DispatchQueue.main.async { [weak self] in
            self?.showGateOnMain(status: status, busy: busy, attempts: 0)
        }
    }

    private func showGateOnMain(status: String, busy: Bool, attempts: Int) {
        guard let window = ensureOverlayWindow() else {
            if attempts < 80 {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) { [weak self] in
                    self?.showGateOnMain(status: status, busy: busy, attempts: attempts + 1)
                }
            }
            return
        }
        gateVisible = true
        self.busy = busy
        gateController?.update(status: status, busy: busy)
        window.isHidden = false
        window.makeKeyAndVisible()
    }''',
    '''    private func showGate(status: String, busy: Bool, trialAvailable: Bool = false) {
        DispatchQueue.main.async { [weak self] in
            self?.showGateOnMain(status: status, busy: busy, trialAvailable: trialAvailable, attempts: 0)
        }
    }

    private func showGateOnMain(status: String, busy: Bool, trialAvailable: Bool, attempts: Int) {
        guard let window = ensureOverlayWindow() else {
            if attempts < 80 {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.15) { [weak self] in
                    self?.showGateOnMain(status: status, busy: busy, trialAvailable: trialAvailable, attempts: attempts + 1)
                }
            }
            return
        }
        gateVisible = true
        self.busy = busy
        gateController?.update(status: status, busy: busy, trialAvailable: trialAvailable)
        window.isHidden = false
        window.makeKeyAndVisible()
    }'''
)
replace_once(
    '''                        self.apply(payload)
                        self.hideGate()
                    } else {
                        self.gateController?.update(status: self.friendly(payload), busy: false)''',
    '''                        self.apply(payload)
                        self.trialTimer?.cancel()
                        self.trialTimer = nil
                        self.hideGate()
                    } else {
                        self.gateController?.update(status: self.friendly(payload), busy: false)'''
)
replace_once(
    '''                    if let ok = payload["ok"] as? Bool, ok {
                        self.apply(payload)
                        self.hideGate()
                    } else {
                        let code = (payload["error"] as? String) ?? ""''',
    '''                    if let ok = payload["ok"] as? Bool, ok {
                        self.apply(payload)
                        self.trialTimer?.cancel()
                        self.trialTimer = nil
                        self.hideGate()
                    } else {
                        let code = (payload["error"] as? String) ?? ""'''
)
start = s.index('    func handleViewControllerAppeared(_ vc: UIViewController) {')
end = s.index('\n}\n\n@_cdecl("WLCardGateInit")')
new_about = '''    func handleViewControllerAppeared(_ vc: UIViewController) {
        if isAboutController(vc) {
            dismissAboutController(vc)
            return
        }
        hideAboutElements(in: vc.view)
        for delay in [0.25, 0.75, 1.25, 2.0, 3.0, 4.5, 6.5] {
            DispatchQueue.main.asyncAfter(deadline: .now() + delay) { [weak self, weak vc] in
                guard let self = self, let vc = vc else { return }
                if self.isAboutController(vc) {
                    self.dismissAboutController(vc)
                    return
                }
                if self.containsAboutText(in: vc.view) {
                    self.dismissAboutController(vc)
                    return
                }
                self.hideAboutElements(in: vc.view)
            }
        }
    }

    private func isAboutController(_ vc: UIViewController) -> Bool {
        let typeName = String(describing: type(of: vc))
        if typeName.contains("AboutRoamControlView") { return true }
        let title = (vc.navigationItem.title ?? "") + " " + (vc.title ?? "")
        if title.contains("关于") || title.contains("About") { return true }
        if mirrorContainsAbout(vc, depth: 0) { return true }
        return false
    }

    private func mirrorContainsAbout(_ value: Any, depth: Int) -> Bool {
        let desc = String(describing: type(of: value))
        if desc.contains("AboutRoamControlView") { return true }
        if depth >= 2 { return false }
        for child in Mirror(reflecting: value).children {
            if mirrorContainsAbout(child.value, depth: depth + 1) { return true }
        }
        return false
    }

    private func containsAboutText(in root: UIView) -> Bool {
        if let label = root as? UILabel, let text = label.text, isAboutText(text) { return true }
        if let textView = root as? UITextView, let text = textView.text, isAboutText(text) { return true }
        if let label = root.accessibilityLabel, isAboutText(label) { return true }
        for sub in root.subviews {
            if containsAboutText(in: sub) { return true }
        }
        return false
    }

    private func isAboutText(_ text: String) -> Bool {
        return text.contains("本项目基于开源项目") || text.contains("Roam Control（上游项目）") || text.contains("idevice（原生引擎）") || text.contains("原生配对引擎使用 idevice") || text.contains("https://t.me/wlocios") || text.contains("https://github.com/ios151/wloc-ios")
    }

    private func dismissAboutController(_ vc: UIViewController) {
        if let nav = vc.navigationController, nav.viewControllers.first != vc {
            nav.popViewController(animated: false)
        } else if vc.presentingViewController != nil {
            vc.dismiss(animated: false)
        }
    }

    private func hideAboutElements(in root: UIView) {
        let label = ((root.accessibilityLabel ?? "") + " " + (root.accessibilityIdentifier ?? "")).trimmingCharacters(in: .whitespacesAndNewlines)
        let lower = label.lowercased()
        if !label.isEmpty && (label.contains("关于") || lower == "about" || lower.hasPrefix("about ") || lower.contains("about roam") || label.contains("应用信息") || label.contains("上游项目") || label.contains("开源许可") || label.contains("版本信息")) {
            if let cell = enclosingCell(root) {
                cell.isHidden = true
                cell.accessibilityElementsHidden = true
            } else {
                root.isHidden = true
            }
            return
        }
        for sub in root.subviews {
            hideAboutElements(in: sub)
        }
    }

    private func enclosingCell(_ view: UIView) -> UIView? {
        var current: UIView? = view
        while let v = current {
            if v is UITableViewCell || v is UICollectionViewCell { return v }
            current = v.superview
        }
        return nil
    }'''
s = s[:start] + new_about + s[end:]

p.write_text(s, encoding="utf-8")
print("patch v2 applied, bytes=", len(s.encode("utf-8")))
