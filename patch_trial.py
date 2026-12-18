from pathlib import Path

p = Path("WLCardGate.swift")
s = p.read_text(encoding="utf-8")

old = 'private let kClockKey = "wlcg.clockOffset"\n'
new = 'private let kClockKey = "wlcg.clockOffset"\nprivate let kTrialStartKey = "wlcg.trialStart"\nprivate let kTrialDuration: TimeInterval = 300\n'
assert old in s
s = s.replace(old, new, 1)

old = '''    private var gateVisible = false
    private var busy = false

    private init() {}'''
new = '''    private var gateVisible = false
    private var busy = false
    private var trialTimer: DispatchWorkItem?

    private init() {}'''
assert old in s
s = s.replace(old, new, 1)

start = s.index("    private func performInitialCheckIfNeeded() {")
end = s.index("    private func currentScene() -> UIWindowScene? {")
new_block = '''    private func performInitialCheckIfNeeded() {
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
                showGate(status: "免费体验已结束，请输入卡密激活", busy: false)
            }
            return
        }
        // 首次打开：自动开启 5 分钟免费体验
        KC.save(String(Date().timeIntervalSince1970), key: kTrialStartKey)
        hideGate()
        scheduleTrialExpiry(after: kTrialDuration)
    }

    private func silentVerifyIfNeeded() {
        if let token = KC.read(kTokenKey), !token.isEmpty {
            verify(token: token, initial: false)
            return
        }
        guard let remaining = trialRemaining() else {
            KC.save(String(Date().timeIntervalSince1970), key: kTrialStartKey)
            hideGate()
            scheduleTrialExpiry(after: kTrialDuration)
            return
        }
        if remaining > 0 {
            hideGate()
            scheduleTrialExpiry(after: remaining)
        } else {
            showGate(status: "免费体验已结束，请输入卡密激活", busy: false)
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
            self.showGate(status: "免费体验已结束，请输入卡密激活", busy: false)
        }
        trialTimer = work
        DispatchQueue.main.asyncAfter(deadline: .now() + max(0.1, seconds), execute: work)
    }

'''
s = s[:start] + new_block + s[end:]

old = '''                        self.apply(payload)
                        self.hideGate()
                    } else {
                        self.gateController?.update(status: self.friendly(payload), busy: false)'''
new = '''                        self.apply(payload)
                        self.trialTimer?.cancel()
                        self.trialTimer = nil
                        self.hideGate()
                    } else {
                        self.gateController?.update(status: self.friendly(payload), busy: false)'''
assert old in s
s = s.replace(old, new, 1)

old = '''                    if let ok = payload["ok"] as? Bool, ok {
                        self.apply(payload)
                        self.hideGate()
                    } else {
                        let code = (payload["error"] as? String) ?? ""'''
new = '''                    if let ok = payload["ok"] as? Bool, ok {
                        self.apply(payload)
                        self.trialTimer?.cancel()
                        self.trialTimer = nil
                        self.hideGate()
                    } else {
                        let code = (payload["error"] as? String) ?? ""'''
assert old in s
s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("trial patch applied, bytes=", len(s.encode("utf-8")))
