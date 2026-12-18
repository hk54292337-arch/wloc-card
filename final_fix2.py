from pathlib import Path
p = Path('WLCardGate.swift')
s = p.read_text(encoding='utf-8')
def rep(old, new, count=1):
    global s
    assert old in s, old[:80]
    s = s.replace(old, new, count)
rep('''private func wlAddGlass(to view: UIView, cornerRadius: CGFloat, style: UIBlurEffect.Style = .systemUltraThinMaterialLight) -> UIVisualEffectView {
    let effect: UIVisualEffect
    if #available(iOS 26.0, *) {
        effect = UIGlassEffect(style: .regular)
    } else {
        effect = UIBlurEffect(style: style)
    }''', '''private func wlAddGlass(to view: UIView, cornerRadius: CGFloat, style: UIBlurEffect.Style = .systemUltraThinMaterialLight, clear: Bool = false) -> UIVisualEffectView {
    let effect: UIVisualEffect
    if #available(iOS 26.0, *) {
        effect = UIGlassEffect(style: clear ? .clear : .regular)
    } else {
        effect = UIBlurEffect(style: clear ? .systemUltraThinMaterialLight : style)
    }''')
rep('UIImage(systemName: "megaphone.fill")', 'UIImage(systemName: "megaphone")')
rep('''        layer.borderWidth = 0.5
        layer.borderColor = UIColor.label.withAlphaComponent(0.08).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.08
        layer.shadowRadius = 10
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22)''', '''        layer.borderWidth = 0.5
        layer.borderColor = UIColor.white.withAlphaComponent(0.42).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.12
        layer.shadowRadius = 12
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22, clear: true)''')
rep('iconView.tintColor = .label', 'iconView.tintColor = UIColor.label.withAlphaComponent(0.88)')
rep('UIImage.SymbolConfiguration(pointSize: 17, weight: .regular)', 'UIImage.SymbolConfiguration(pointSize: 18, weight: .medium)')
rep('UIImage(systemName: "creditcard.fill")', 'UIImage(systemName: "creditcard")')
rep('''        layer.borderWidth = 0.5
        layer.borderColor = UIColor.label.withAlphaComponent(0.08).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.08
        layer.shadowRadius = 10
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22)''', '''        layer.borderWidth = 0.5
        layer.borderColor = UIColor.white.withAlphaComponent(0.42).cgColor
        layer.shadowColor = UIColor.black.cgColor
        layer.shadowOpacity = 0.12
        layer.shadowRadius = 12
        layer.shadowOffset = CGSize(width: 0, height: 4)
        wlAddGlass(to: self, cornerRadius: 22, clear: true)''')
s = s.replace('constant: 132', 'constant: 138')
p.write_text(s, encoding='utf-8')
print('final_fix2 ok', len(s))
