import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
p = root / 'WLCardGate.swift'
s = p.read_text(encoding='utf-8')

def rep(old, new, required=True):
    global s
    if old not in s:
        if required:
            print('MISSING:', old[:90].replace('\n', '\\n'))
        return
    s = s.replace(old, new, 1)

# ---------- crash fix ----------
rep('if let data = data, let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any] {',
    'if let data = data, let raw = try? JSONSerialization.jsonObject(with: data), let obj = raw as? [String: Any] {')
rep('// self.hideAboutViaAccessibility()', 'self.hideAboutViaAccessibility()', required=False)

# ---------- shared liquid glass helper ----------
helper = '''
private func wlAddGlass(to view: UIView, cornerRadius: CGFloat, style: UIBlurEffect.Style = .systemUltraThinMaterialLight) -> UIVisualEffectView {
    let glass = UIVisualEffectView(effect: UIBlurEffect(style: style))
    glass.translatesAutoresizingMaskIntoConstraints = false
    glass.isUserInteractionEnabled = false
    glass.layer.cornerRadius = cornerRadius
    glass.layer.cornerCurve = .continuous
    glass.clipsToBounds = true
    view.insertSubview(glass, at: 0)
    NSLayoutConstraint.activate([
        glass.leadingAnchor.constraint(equalTo: view.leadingAnchor),
        glass.trailingAnchor.constraint(equalTo: view.trailingAnchor),
        glass.topAnchor.constraint(equalTo: view.topAnchor),
        glass.bottomAnchor.constraint(equalTo: view.bottomAnchor)
    ])
    return glass
}

private func wlAddBackdrop(to view: UIView) {
    let blur = UIVisualEffectView(effect: UIBlurEffect(style: .systemUltraThinMaterialDark))
    blur.translatesAutoresizingMaskIntoConstraints = false
    blur.isUserInteractionEnabled = false
    view.insertSubview(blur, at: 0)
    NSLayoutConstraint.activate([
        blur.leadingAnchor.constraint(equalTo: view.leadingAnchor),
        blur.trailingAnchor.constraint(equalTo: view.trailingAnchor),
        blur.topAnchor.constraint(equalTo: view.topAnchor),
        blur.bottomAnchor.constraint(equalTo: view.bottomAnchor)
    ])
}
'''
rep('final class WLCardGateViewController: UIViewController, UITextFieldDelegate {',
    helper + '\nfinal class WLCardGateViewController: UIViewController, UITextFieldDelegate {')

# ---------- gate window + card liquid glass ----------
rep('window.backgroundColor = .systemGroupedBackground', 'window.backgroundColor = .clear')
rep('''        view.backgroundColor = .systemGroupedBackground

        cardView.translatesAutoresizingMaskIntoConstraints = false
        cardView.backgroundColor = .secondarySystemGroupedBackground
        cardView.layer.cornerRadius = 24
        cardView.layer.cornerCurve = .continuous
        cardView.layer.shadowColor = UIColor.black.cgColor
        cardView.layer.shadowOpacity = 0.08
        cardView.layer.shadowRadius = 18
        cardView.layer.shadowOffset = CGSize(width: 0, height: 8)''', '''        view.backgroundColor = .clear
        wlAddBackdrop(to: view)

        cardView.translatesAutoresizingMaskIntoConstraints = false
        cardView.backgroundColor = .clear
        cardView.layer.cornerRadius = 28
        cardView.layer.cornerCurve = .continuous
        cardView.layer.borderWidth = 1
        cardView.layer.borderColor = UIColor.white.withAlphaComponent(0.75).cgColor
        cardView.layer.shadowColor = UIColor.black.cgColor
        cardView.layer.shadowOpacity = 0.16
        cardView.layer.shadowRadius = 30
        cardView.layer.shadowOffset = CGSize(width: 0, height: 12)
        wlAddGlass(to: cardView, cornerRadius: 28)''')

rep('''        codeField.backgroundColor = .tertiarySystemGroupedBackground
        codeField.layer.cornerRadius = 13
        codeField.layer.cornerCurve = .continuous''', '''        codeField.backgroundColor = UIColor.white.withAlphaComponent(0.32)
        codeField.textColor = .label
        codeField.placeholder = "请输入卡密"
        codeField.layer.cornerRadius = 15
        codeField.layer.cornerCurve = .continuous
        codeField.layer.borderWidth = 1
        codeField.layer.borderColor = UIColor.white.withAlphaComponent(0.7).cgColor''')
rep('''        activateButton.backgroundColor = .systemBlue
        activateButton.layer.cornerRadius = 13
        activateButton.layer.cornerCurve = .continuous''', '''        activateButton.backgroundColor = UIColor.systemBlue.withAlphaComponent(0.9)
        activateButton.layer.cornerRadius = 26
        activateButton.layer.cornerCurve = .continuous
        activateButton.layer.borderWidth = 1
        activateButton.layer.borderColor = UIColor.white.withAlphaComponent(0.45).cgColor''')
rep('''        trialButton.setTitleColor(.systemBlue, for: .normal)
        trialButton.heightAnchor.constraint(equalToConstant: 44).isActive = true''', '''        trialButton.setTitleColor(.systemBlue, for: .normal)
        trialButton.backgroundColor = UIColor.white.withAlphaComponent(0.35)
        trialButton.layer.cornerRadius = 13
        trialButton.layer.cornerCurve = .continuous
        trialButton.layer.borderWidth = 1
        trialButton.layer.borderColor = UIColor.white.withAlphaComponent(0.65).cgColor
        trialButton.heightAnchor.constraint(equalToConstant: 44).isActive = true''')

# ---------- notice button + quota button setup ----------
rep('''        let pill = WLNoticePill()
        pill.onTap = { [weak self] in self?.openNoticeDetail() }
        vc.view.addSubview(pill)
        NSLayoutConstraint.activate([
            pill.centerXAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.centerXAnchor),
            pill.topAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.topAnchor, constant: 4)
        ])
        window.interactiveView = pill''', '''        let pill = WLNoticePill()
        pill.onTap = { [weak self] in self?.openNoticeDetail() }
        let quota = WLQuotaButton()
        quota.onTap = { [weak self] in self?.openQuotaDetail() }
        let stack = UIStackView(arrangedSubviews: [pill, quota])
        stack.axis = .vertical
        stack.spacing = 10
        stack.alignment = .trailing
        stack.translatesAutoresizingMaskIntoConstraints = false
        vc.view.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.trailingAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.trailingAnchor, constant: -16),
            stack.topAnchor.constraint(equalTo: vc.view.safeAreaLayoutGuide.topAnchor, constant: 98)
        ])
        window.interactiveView = stack''')

rep('''    private func openNoticeDetail() {
        guard let item = currentNotice, let scene = currentScene() else { return }
        let w = UIWindow(windowScene: scene)''', '''    private func openNoticeDetail() {
        guard let item = currentNotice else { return }
        openDetail(item: item)
    }

    private func openQuotaDetail() {
        let q = quotaInfo()
        let item = WLNoticeItem(id: "quota", title: "授权剩余时长", text: "\\(q.0)\\n\\(q.1)\\n设备码：\\(String(deviceID.prefix(8)))", button: "知道了", url: "", once: false)
        openDetail(item: item)
    }

    private func quotaInfo() -> (String, String) {
        if let token = KC.read(kTokenKey), !token.isEmpty {
            if let exp = UserDefaults.standard.object(forKey: kExpiryKey) as? Double, exp > 0 {
                let rem = Int(exp - currentDate.timeIntervalSince1970)
                if rem <= 0 { return ("授权已到期", "请续费后重新激活") }
                let d = rem / 86400
                let h = (rem % 86400) / 3600
                let m = (rem % 3600) / 60
                let sc = rem % 60
                let text = d > 0 ? "剩余 \\(d)天 \\(h)小时 \\(m)分" : (h > 0 ? "剩余 \\(h)小时 \\(m)分 \\(sc)秒" : "剩余 \\(m)分 \\(sc)秒")
                let df = DateFormatter()
                df.locale = Locale(identifier: "zh_CN")
                df.dateFormat = "yyyy-MM-dd HH:mm"
                return (text, "到期时间：\\(df.string(from: Date(timeIntervalSince1970: exp)))")
            }
            return ("已激活", "正在同步到期时间…")
        }
        if let rem = trialRemaining(), rem > 0 {
            let t = Int(rem)
            return ("免费体验剩余 \\(t / 60)分 \\(t % 60)秒", "体验结束后请输入卡密激活")
        }
        return ("未激活", "请输入卡密激活")
    }

    private func openDetail(item: WLNoticeItem) {
        guard let scene = currentScene() else { return }
        let w = UIWindow(windowScene: scene)''')

# ---------- pill glass style ----------
rep('''        translatesAutoresizingMaskIntoConstraints = false
        backgroundColor = UIColor.secondarySystemGroupedBackground.withAlphaComponent(0.97)
        layer.cornerRadius = 18
        layer.cornerCurve = .continuous
        layer.borderWidth = 0.5
        layer.borderColor = UIColor.systemBlue.withAlphaComponent(0.28).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.10
        layer.shadowRadius = 10
        layer.shadowOffset = CGSize(width: 0, height: 4)''', '''        translatesAutoresizingMaskIntoConstraints = false
        backgroundColor = .clear
        layer.cornerRadius = 24
        layer.cornerCurve = .continuous
        layer.borderWidth = 1.0
        layer.borderColor = UIColor.white.withAlphaComponent(0.8).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.16
        layer.shadowRadius = 14
        layer.shadowOffset = CGSize(width: 0, height: 6)
        wlAddGlass(to: self, cornerRadius: 24)''')
rep('UIImage.SymbolConfiguration(pointSize: 12, weight: .semibold)', 'UIImage.SymbolConfiguration(pointSize: 19, weight: .semibold)')
old_cons = '''        NSLayoutConstraint.activate([
            heightAnchor.constraint(equalToConstant: 36),
            widthAnchor.constraint(lessThanOrEqualToConstant: 236),
            iconView.leadingAnchor.constraint(equalTo: leadingAnchor, constant: 12),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 16),
            iconView.heightAnchor.constraint(equalToConstant: 14),
            label.leadingAnchor.constraint(equalTo: iconView.trailingAnchor, constant: 6),
            label.centerYAnchor.constraint(equalTo: centerYAnchor),
            label.trailingAnchor.constraint(lessThanOrEqualTo: trailingAnchor, constant: -14),
            dot.centerYAnchor.constraint(equalTo: centerYAnchor),
            dot.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -8),
            dot.widthAnchor.constraint(equalToConstant: 6),
            dot.heightAnchor.constraint(equalToConstant: 6)
        ])'''
new_cons = '''        NSLayoutConstraint.activate([
            widthAnchor.constraint(equalToConstant: 48),
            heightAnchor.constraint(equalToConstant: 48),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 22),
            iconView.heightAnchor.constraint(equalToConstant: 20),
            dot.trailingAnchor.constraint(equalTo: trailingAnchor, constant: -9),
            dot.topAnchor.constraint(equalTo: topAnchor, constant: 9),
            dot.widthAnchor.constraint(equalToConstant: 7),
            dot.heightAnchor.constraint(equalToConstant: 7)
        ])
        label.isHidden = true'''
rep(old_cons, new_cons)
rep('''    func configure(title: String) {
        label.text = title.isEmpty ? "公告" : title
        label.accessibilityLabel = "公告：\\(label.text ?? "")"
    }''', '''    func configure(title: String, text: String = "") {
        let t = title.isEmpty ? "公告" : title
        let body = text.trimmingCharacters(in: .whitespacesAndNewlines)
        label.text = body.isEmpty ? t : "\\(t)：\\(body)"
        label.accessibilityLabel = label.text
    }''')
rep('noticePill?.configure(title: item.title)', 'noticePill?.configure(title: item.title, text: item.text)')

# ---------- notice detail liquid glass ----------
rep('''        view.backgroundColor = UIColor.black.withAlphaComponent(0.28)
        let tap = UITapGestureRecognizer(target: self, action: #selector(closeTapped))''', '''        view.backgroundColor = .clear
        wlAddBackdrop(to: view)
        let tap = UITapGestureRecognizer(target: self, action: #selector(closeTapped))''')
rep('''        cardView.translatesAutoresizingMaskIntoConstraints = false
        cardView.backgroundColor = .secondarySystemGroupedBackground
        cardView.layer.cornerRadius = 24
        cardView.layer.cornerCurve = .continuous
        view.addSubview(cardView)''', '''        cardView.translatesAutoresizingMaskIntoConstraints = false
        cardView.backgroundColor = .clear
        cardView.layer.cornerRadius = 28
        cardView.layer.cornerCurve = .continuous
        cardView.layer.borderWidth = 1
        cardView.layer.borderColor = UIColor.white.withAlphaComponent(0.8).cgColor
        cardView.layer.shadowColor = UIColor.black.cgColor
        cardView.layer.shadowOpacity = 0.16
        cardView.layer.shadowRadius = 30
        cardView.layer.shadowOffset = CGSize(width: 0, height: 12)
        view.addSubview(cardView)
        wlAddGlass(to: cardView, cornerRadius: 28)''')
rep('''        actionButton.backgroundColor = .systemBlue
        actionButton.layer.cornerRadius = 13
        actionButton.layer.cornerCurve = .continuous''', '''        actionButton.backgroundColor = UIColor.systemBlue.withAlphaComponent(0.9)
        actionButton.layer.cornerRadius = 26
        actionButton.layer.cornerCurve = .continuous
        actionButton.layer.borderWidth = 1
        actionButton.layer.borderColor = UIColor.white.withAlphaComponent(0.45).cgColor''')
rep('''        closeButton.tintColor = .secondaryLabel
        closeButton.addTarget(self, action: #selector(closeTapped), for: .touchUpInside)''', '''        closeButton.tintColor = .secondaryLabel
        closeButton.backgroundColor = UIColor.white.withAlphaComponent(0.35)
        closeButton.layer.cornerRadius = 16
        closeButton.addTarget(self, action: #selector(closeTapped), for: .touchUpInside)''')

# ---------- hide sidebar settings tile ----------
rep('''                let text = (el.accessibilityLabel ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
                if text.isEmpty || !isAboutRowText(text) { continue }''', '''                let text = (el.accessibilityLabel ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
                if text == "设置" {
                    let f = el.accessibilityFrame
                    let pp = window.convert(CGPoint(x: f.midX, y: f.midY), from: nil)
                    if f.midX < window.bounds.width * 0.35, let hit = window.hitTest(pp, with: nil) {
                        hit.isHidden = true
                        hit.isUserInteractionEnabled = false
                        if let sup = hit.superview, sup.bounds.width < 130, sup.bounds.height < 130 { sup.isHidden = true; sup.isUserInteractionEnabled = false }
                    }
                    continue
                }
                if text.isEmpty || !isAboutRowText(text) { continue }''')

# ---------- quota card button (liquid glass) ----------
s += '''

final class WLQuotaButton: UIView {
    var onTap: (() -> Void)?
    private let iconView = UIImageView(image: UIImage(systemName: "creditcard.fill"))

    override init(frame: CGRect) {
        super.init(frame: frame)
        translatesAutoresizingMaskIntoConstraints = false
        backgroundColor = .clear
        layer.cornerRadius = 24
        layer.cornerCurve = .continuous
        layer.borderWidth = 1.0
        layer.borderColor = UIColor.white.withAlphaComponent(0.8).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.16
        layer.shadowRadius = 14
        layer.shadowOffset = CGSize(width: 0, height: 6)
        wlAddGlass(to: self, cornerRadius: 24)
        iconView.translatesAutoresizingMaskIntoConstraints = false
        iconView.tintColor = .systemBlue
        iconView.contentMode = .scaleAspectFit
        iconView.preferredSymbolConfiguration = UIImage.SymbolConfiguration(pointSize: 18, weight: .semibold)
        addSubview(iconView)
        NSLayoutConstraint.activate([
            widthAnchor.constraint(equalToConstant: 48),
            heightAnchor.constraint(equalToConstant: 48),
            iconView.centerXAnchor.constraint(equalTo: centerXAnchor),
            iconView.centerYAnchor.constraint(equalTo: centerYAnchor),
            iconView.widthAnchor.constraint(equalToConstant: 22),
            iconView.heightAnchor.constraint(equalToConstant: 18)
        ])
        addGestureRecognizer(UITapGestureRecognizer(target: self, action: #selector(tapped)))
    }
    required init?(coder: NSCoder) { fatalError("init(coder:) has not been implemented") }
    @objc private func tapped() { onTap?() }
}
'''
p.write_text(s, encoding='utf-8')
print('patch_wloc done, bytes', len(s))
