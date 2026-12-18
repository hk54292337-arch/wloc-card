from pathlib import Path

p = Path("WLCardGate.swift")
s = p.read_text(encoding="utf-8")

def rep(old, new):
    global s
    assert old in s, f"missing: {old[:80]}"
    s = s.replace(old, new, 1)

rep('''        let scroll = UIScrollView()
        scroll.translatesAutoresizingMaskIntoConstraints = false
        scroll.alwaysBounceVertical = true
        scroll.keyboardDismissMode = .interactive
        view.addSubview(scroll)

        cardView.translatesAutoresizingMaskIntoConstraints = false''',
'''        cardView.translatesAutoresizingMaskIntoConstraints = false''')
rep('        scroll.addSubview(cardView)', '        view.addSubview(cardView)')
rep('''        NSLayoutConstraint.activate([
            scroll.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            scroll.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            scroll.topAnchor.constraint(equalTo: view.topAnchor),
            scroll.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            cardView.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor, constant: 22),
            cardView.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor, constant: -22),
            cardView.topAnchor.constraint(greaterThanOrEqualTo: scroll.contentLayoutGuide.topAnchor, constant: 36),
            cardView.bottomAnchor.constraint(lessThanOrEqualTo: scroll.contentLayoutGuide.bottomAnchor, constant: -28),
            cardView.centerYAnchor.constraint(equalTo: scroll.frameLayoutGuide.centerYAnchor, constant: -22)
        ])''',
'''        let widthConstraint = cardView.widthAnchor.constraint(equalTo: view.safeAreaLayoutGuide.widthAnchor, constant: -44)
        widthConstraint.priority = UILayoutPriority(999)
        let centerY = cardView.centerYAnchor.constraint(equalTo: view.centerYAnchor, constant: -16)
        centerY.priority = .defaultHigh
        NSLayoutConstraint.activate([
            cardView.centerXAnchor.constraint(equalTo: view.safeAreaLayoutGuide.centerXAnchor),
            cardView.leadingAnchor.constraint(greaterThanOrEqualTo: view.safeAreaLayoutGuide.leadingAnchor, constant: 22),
            cardView.trailingAnchor.constraint(lessThanOrEqualTo: view.safeAreaLayoutGuide.trailingAnchor, constant: -22),
            cardView.widthAnchor.constraint(lessThanOrEqualToConstant: 420),
            cardView.topAnchor.constraint(greaterThanOrEqualTo: view.safeAreaLayoutGuide.topAnchor, constant: 12),
            cardView.bottomAnchor.constraint(lessThanOrEqualTo: view.keyboardLayoutGuide.topAnchor, constant: -12),
            widthConstraint,
            centerY
        ])''')
rep('        stack.spacing = 14\n', '        stack.spacing = 12\n')
rep('            stack.topAnchor.constraint(equalTo: cardView.topAnchor, constant: 26),\n            stack.bottomAnchor.constraint(equalTo: cardView.bottomAnchor, constant: -22)',
    '            stack.topAnchor.constraint(equalTo: cardView.topAnchor, constant: 22),\n            stack.bottomAnchor.constraint(equalTo: cardView.bottomAnchor, constant: -20)')
rep('        stack.setCustomSpacing(22, after: subtitleLabel)\n', '        stack.setCustomSpacing(16, after: subtitleLabel)\n')

p.write_text(s, encoding="utf-8")
print("layout patch applied, bytes=", len(s.encode("utf-8")))

# ---- full-screen overlay window fix (popup size / offset) ----
rep2_old = '''        let window = UIWindow(windowScene: scene)
        window.backgroundColor = .systemGroupedBackground'''
rep2_new = '''        let window = UIWindow(windowScene: scene)
        window.frame = scene.screen.bounds
        window.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        window.backgroundColor = .systemGroupedBackground'''
assert rep2_old in s
s = s.replace(rep2_old, rep2_new, 1)

rep3_old = '''        window.isHidden = false
        window.makeKeyAndVisible()'''
rep3_new = '''        if let scene = window.windowScene {
            let full = scene.screen.bounds
            if full.width > 0 && full.height > 0 {
                window.frame = full
            }
        }
        window.isHidden = false
        window.makeKeyAndVisible()
        window.layoutIfNeeded()'''
assert rep3_old in s
s = s.replace(rep3_old, rep3_new, 1)

p.write_text(s, encoding="utf-8")
print("window fix applied, bytes=", len(s.encode("utf-8")))
