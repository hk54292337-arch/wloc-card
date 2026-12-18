from pathlib import Path
p = Path('WLCardGate.swift')
s = p.read_text(encoding='utf-8')
old = '''    let glass = UIVisualEffectView(effect: UIBlurEffect(style: style))'''
new = '''    let effect: UIVisualEffect
    if #available(iOS 26.0, *) {
        effect = UIGlassEffect(style: .regular)
    } else {
        effect = UIBlurEffect(style: style)
    }
    let glass = UIVisualEffectView(effect: effect)'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace('stack.alignment = .trailing', 'stack.alignment = .leading', 1)
s = s.replace('stack.trailingAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.trailingAnchor, constant: -16)', 'stack.leadingAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.leadingAnchor, constant: 16)', 1)
s = s.replace('constant: 98', 'constant: 132', 1)
old = '''        translatesAutoresizingMaskIntoConstraints = false
        backgroundColor = .clear
        layer.cornerRadius = 24
        layer.cornerCurve = .continuous
        layer.borderWidth = 1.0
        layer.borderColor = UIColor.white.withAlphaComponent(0.8).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.16
        layer.shadowRadius = 14
        layer.shadowOffset = CGSize(width: 0, height: 6)
        wlAddGlass(to: self, cornerRadius: 24)'''
new = '''        translatesAutoresizingMaskIntoConstraints = false
        backgroundColor = .clear
        layer.cornerRadius = 22
        layer.cornerCurve = .continuous
        layer.borderWidth = 0.5
        layer.borderColor = UIColor.label.withAlphaComponent(0.08).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.08
        layer.shadowRadius = 10
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22)'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace('iconView.tintColor = .systemBlue', 'iconView.tintColor = .label')
s = s.replace('UIImage.SymbolConfiguration(pointSize: 19, weight: .semibold)', 'UIImage.SymbolConfiguration(pointSize: 17, weight: .regular)')
s = s.replace('''            widthAnchor.constraint(equalToConstant: 48),
            heightAnchor.constraint(equalToConstant: 48),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 22),
            iconView.heightAnchor.constraint(equalToConstant: 20),''', '''            widthAnchor.constraint(equalToConstant: 44),
            heightAnchor.constraint(equalToConstant: 44),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 19),
            iconView.heightAnchor.constraint(equalToConstant: 17),''', 1)
s = s.replace('        label.isHidden = true', '        label.isHidden = true\n        dot.isHidden = true', 1)
old = '''        backgroundColor = .clear
        layer.cornerRadius = 24
        layer.cornerCurve = .continuous
        layer.borderWidth = 1.0
        layer.borderColor = UIColor.white.withAlphaComponent(0.8).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.16
        layer.shadowRadius = 14
        layer.shadowOffset = CGSize(width: 0, height: 6)
        wlAddGlass(to: self, cornerRadius: 24)'''
new = '''        backgroundColor = .clear
        layer.cornerRadius = 22
        layer.cornerCurve = .continuous
        layer.borderWidth = 0.5
        layer.borderColor = UIColor.label.withAlphaComponent(0.08).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.08
        layer.shadowRadius = 10
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22)'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace('''        iconView.preferredSymbolConfiguration = UIImage.SymbolConfiguration(pointSize: 18, weight: .semibold)
        addSubview(iconView)
        NSLayoutConstraint.activate([
            widthAnchor.constraint(equalToConstant: 48),
            heightAnchor.constraint(equalToConstant: 48),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 22),
            iconView.heightAnchor.constraint(equalToConstant: 18)''', '''        iconView.preferredSymbolConfiguration = UIImage.SymbolConfiguration(pointSize: 17, weight: .regular)
        addSubview(iconView)
        NSLayoutConstraint.activate([
            widthAnchor.constraint(equalToConstant: 44),
            heightAnchor.constraint(equalToConstant: 44),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 19),
            iconView.heightAnchor.constraint(equalToConstant: 16)''', 1)
old = '    private var shownExpiredGate = false\n'
new = '''    private var shownExpiredGate = false
    private var settingsMaskTimer: DispatchSourceTimer?
    private weak var settingsMaskView: UIView?
'''
assert old in s
s = s.replace(old, new, 1)
old = '''        DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) { [weak self] in
            self?.performInitialCheckIfNeeded()
        }'''
new = '''        let smt = DispatchSource.makeTimerSource(queue: .main)
        smt.schedule(deadline: .now() + 0.25, repeating: 0.3)
        smt.setEventHandler { [weak self] in self?.updateSettingsMask() }
        settingsMaskTimer = smt
        smt.resume()
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) { [weak self] in
            self?.performInitialCheckIfNeeded()
        }'''
assert old in s
s = s.replace(old, new, 1)
old = '    private func isAboutController(_ vc: UIViewController) -> Bool {'
new = '''    private func updateSettingsMask() {
        guard let scene = currentScene(), scene.activationState == .foregroundActive else {
            settingsMaskView?.removeFromSuperview()
            return
        }
        var targetWindow: UIWindow?
        var targetRect: CGRect = .null
        for w in scene.windows where w !== overlayWindow && w !== noticeWindow && w !== noticeDetailWindow && !w.isHidden && w.windowLevel <= UIWindow.Level.normal + 1 {
            let els = collectAccessibilityElements(from: w, depth: 0)
            for el in els {
                let text = (el.accessibilityLabel ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
                guard text == "设置" else { continue }
                let f = el.accessibilityFrame
                guard f.width > 0, f.height > 0, f.midX < w.bounds.width * 0.4, f.midY > 90, f.midY < w.bounds.height - 90 else { continue }
                let local = w.convert(f, from: nil)
                targetWindow = w
                targetRect = CGRect(x: 1, y: local.minY - 4, width: 40, height: min(max(local.height + 8, 42), 56))
                break
            }
            if targetWindow != nil { break }
        }
        guard let w = targetWindow, !targetRect.isNull else {
            settingsMaskView?.removeFromSuperview()
            settingsMaskView = nil
            return
        }
        let mask: UIView
        if let existing = settingsMaskView, existing.superview === w {
            mask = existing
        } else {
            settingsMaskView?.removeFromSuperview()
            let v = UIVisualEffectView(effect: UIBlurEffect(style: .systemUltraThinMaterialLight))
            v.layer.cornerRadius = 12
            v.layer.cornerCurve = .continuous
            v.clipsToBounds = true
            v.isUserInteractionEnabled = true
            w.addSubview(v)
            settingsMaskView = v
            mask = v
        }
        mask.frame = targetRect
        w.bringSubviewToFront(mask)
    }

    private func isAboutController(_ vc: UIViewController) -> Bool {'''
assert old in s
s = s.replace(old, new, 1)
p.write_text(s, encoding='utf-8')
print('final_fix ok', len(s))
