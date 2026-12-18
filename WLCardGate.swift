import UIKit
import Foundation
import CryptoKit
import Security

private let kBaseURL = "https://api.gggggka.bond/license"
private let kPublicKey = "sSvtgFE5TZ1GyaWqPIy6JYOckrSD_jBHXFotZbo1CUg"
private let kService = "com.yu9191.wloc.wlcard"
private let kTokenKey = "wlcg.token"
private let kDeviceKey = "wlcg.device"
private let kExpiryKey = "wlcg.expires"
private let kClockKey = "wlcg.clockOffset"

private enum KC {
    static func read(_ key: String) -> String? {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: kService,
            kSecAttrAccount as String: key,
            kSecReturnData as String: true,
            kSecMatchLimit as String: kSecMatchLimitOne
        ]
        var out: CFTypeRef?
        let status = SecItemCopyMatching(query as CFDictionary, &out)
        guard status == errSecSuccess, let data = out as? Data else { return nil }
        return String(data: data, encoding: .utf8)
    }

    static func save(_ value: String, key: String) {
        delete(key)
        let attrs: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: kService,
            kSecAttrAccount as String: key,
            kSecAttrAccessible as String: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly,
            kSecValueData as String: Data(value.utf8)
        ]
        _ = SecItemAdd(attrs as CFDictionary, nil)
    }

    static func delete(_ key: String) {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: kService,
            kSecAttrAccount as String: key
        ]
        _ = SecItemDelete(query as CFDictionary)
    }
}

extension UIViewController {
    @objc func wlcg_viewDidAppear(_ animated: Bool) {
        self.wlcg_viewDidAppear(animated)
        DispatchQueue.main.async {
            WLCardGate.shared.handleViewControllerAppeared(self)
        }
    }
}

final class WLCardGateViewController: UIViewController, UITextFieldDelegate {
    private let cardView = UIView()
    private let titleLabel = UILabel()
    private let subtitleLabel = UILabel()
    private let codeField = UITextField()
    private let activateButton = UIButton(type: .system)
    private let statusLabel = UILabel()
    private let deviceLabel = UILabel()
    private let spinner = UIActivityIndicatorView(style: .medium)
    private let footerLabel = UILabel()
    private let stack = UIStackView()
    private var busy = false

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = .systemGroupedBackground

        let scroll = UIScrollView()
        scroll.translatesAutoresizingMaskIntoConstraints = false
        scroll.alwaysBounceVertical = true
        scroll.keyboardDismissMode = .interactive
        view.addSubview(scroll)

        cardView.translatesAutoresizingMaskIntoConstraints = false
        cardView.backgroundColor = .secondarySystemGroupedBackground
        cardView.layer.cornerRadius = 24
        cardView.layer.cornerCurve = .continuous
        cardView.layer.shadowColor = UIColor.black.cgColor
        cardView.layer.shadowOpacity = 0.08
        cardView.layer.shadowRadius = 18
        cardView.layer.shadowOffset = CGSize(width: 0, height: 8)
        scroll.addSubview(cardView)

        NSLayoutConstraint.activate([
            scroll.leadingAnchor.constraint(equalTo: view.leadingAnchor),
            scroll.trailingAnchor.constraint(equalTo: view.trailingAnchor),
            scroll.topAnchor.constraint(equalTo: view.topAnchor),
            scroll.bottomAnchor.constraint(equalTo: view.bottomAnchor),
            cardView.leadingAnchor.constraint(equalTo: scroll.contentLayoutGuide.leadingAnchor, constant: 22),
            cardView.trailingAnchor.constraint(equalTo: scroll.contentLayoutGuide.trailingAnchor, constant: -22),
            cardView.topAnchor.constraint(greaterThanOrEqualTo: scroll.contentLayoutGuide.topAnchor, constant: 36),
            cardView.bottomAnchor.constraint(lessThanOrEqualTo: scroll.contentLayoutGuide.bottomAnchor, constant: -28),
            cardView.centerYAnchor.constraint(equalTo: scroll.frameLayoutGuide.centerYAnchor, constant: -22)
        ])

        stack.translatesAutoresizingMaskIntoConstraints = false
        stack.axis = .vertical
        stack.alignment = .fill
        stack.spacing = 14
        cardView.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: cardView.leadingAnchor, constant: 22),
            stack.trailingAnchor.constraint(equalTo: cardView.trailingAnchor, constant: -22),
            stack.topAnchor.constraint(equalTo: cardView.topAnchor, constant: 26),
            stack.bottomAnchor.constraint(equalTo: cardView.bottomAnchor, constant: -22)
        ])

        titleLabel.text = "iOS位置"
        titleLabel.font = .systemFont(ofSize: 28, weight: .bold)
        titleLabel.textAlignment = .center
        titleLabel.textColor = .label

        subtitleLabel.text = "输入卡密激活后使用"
        subtitleLabel.font = .systemFont(ofSize: 15, weight: .regular)
        subtitleLabel.textAlignment = .center
        subtitleLabel.textColor = .secondaryLabel
        subtitleLabel.numberOfLines = 0

        codeField.placeholder = "请输入卡密"
        codeField.borderStyle = .none
        codeField.backgroundColor = .tertiarySystemGroupedBackground
        codeField.layer.cornerRadius = 13
        codeField.layer.cornerCurve = .continuous
        codeField.font = .systemFont(ofSize: 17, weight: .medium)
        codeField.autocapitalizationType = .none
        codeField.autocorrectionType = .no
        codeField.spellCheckingType = .no
        codeField.clearButtonMode = .whileEditing
        codeField.returnKeyType = .done
        codeField.delegate = self
        codeField.leftView = UIView(frame: CGRect(x: 0, y: 0, width: 14, height: 1))
        codeField.leftViewMode = .always
        codeField.rightView = UIView(frame: CGRect(x: 0, y: 0, width: 8, height: 1))
        codeField.rightViewMode = .unlessEditing
        codeField.heightAnchor.constraint(equalToConstant: 52).isActive = true

        activateButton.setTitle("激活", for: .normal)
        activateButton.titleLabel?.font = .systemFont(ofSize: 17, weight: .semibold)
        activateButton.setTitleColor(.white, for: .normal)
        activateButton.backgroundColor = .systemBlue
        activateButton.layer.cornerRadius = 13
        activateButton.layer.cornerCurve = .continuous
        activateButton.heightAnchor.constraint(equalToConstant: 52).isActive = true
        activateButton.addTarget(self, action: #selector(submitTapped), for: .touchUpInside)

        let statusRow = UIStackView()
        statusRow.axis = .horizontal
        statusRow.alignment = .center
        statusRow.spacing = 8
        spinner.hidesWhenStopped = true
        spinner.color = .secondaryLabel
        spinner.transform = CGAffineTransform(scaleX: 0.8, y: 0.8)
        statusRow.addArrangedSubview(spinner)
        statusLabel.font = .systemFont(ofSize: 14, weight: .medium)
        statusLabel.textColor = .secondaryLabel
        statusLabel.numberOfLines = 0
        statusLabel.textAlignment = .left
        statusRow.addArrangedSubview(statusLabel)

        deviceLabel.font = .monospacedSystemFont(ofSize: 13, weight: .regular)
        deviceLabel.textColor = .tertiaryLabel
        deviceLabel.textAlignment = .center
        let rawDevice = WLCardGate.shared.deviceID
        deviceLabel.text = "设备码 \(String(rawDevice.replacingOccurrences(of: "-", with: "").prefix(8)))"
        deviceLabel.text = deviceLabel.text?.uppercased()

        footerLabel.text = "授权仅绑定当前设备，请妥善保管卡密"
        footerLabel.font = .systemFont(ofSize: 12, weight: .regular)
        footerLabel.textColor = .tertiaryLabel
        footerLabel.textAlignment = .center
        footerLabel.numberOfLines = 0

        stack.addArrangedSubview(titleLabel)
        stack.addArrangedSubview(subtitleLabel)
        stack.setCustomSpacing(22, after: subtitleLabel)
        stack.addArrangedSubview(codeField)
        stack.addArrangedSubview(activateButton)
        stack.addArrangedSubview(statusRow)
        stack.addArrangedSubview(deviceLabel)
        stack.setCustomSpacing(18, after: deviceLabel)
        stack.addArrangedSubview(footerLabel)

        let tap = UITapGestureRecognizer(target: self, action: #selector(dismissKeyboard))
        tap.cancelsTouchesInView = false
        view.addGestureRecognizer(tap)
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        if !busy {
            codeField.becomeFirstResponder()
        }
    }

    func update(status: String, busy: Bool) {
        self.busy = busy
        statusLabel.text = status
        statusLabel.textColor = busy ? .secondaryLabel : .systemOrange
        if busy {
            spinner.startAnimating()
            activateButton.isEnabled = false
            activateButton.alpha = 0.55
            codeField.isEnabled = false
            activateButton.setTitle("正在验证…", for: .normal)
        } else {
            spinner.stopAnimating()
            activateButton.isEnabled = true
            activateButton.alpha = 1
            codeField.isEnabled = true
            activateButton.setTitle("激活", for: .normal)
        }
    }

    @objc private func submitTapped() {
        guard !busy else { return }
        codeField.resignFirstResponder()
        WLCardGate.shared.activate(codeField.text ?? "")
    }

    func textFieldShouldReturn(_ textField: UITextField) -> Bool {
        submitTapped()
        return true
    }

    @objc private func dismissKeyboard() {
        view.endEditing(true)
    }
}

final class WLCardGate {
    static let shared = WLCardGate()

    private var overlayWindow: UIWindow?
    private var gateController: WLCardGateViewController?
    private var started = false
    private var didInitialCheck = false
    private var gateVisible = false
    private var busy = false

    private init() {}

    func start() {
        guard !started else { return }
        started = true
        installViewControllerHook()
        let nc = NotificationCenter.default
        nc.addObserver(self, selector: #selector(onBecameActive), name: UIApplication.didBecomeActiveNotification, object: nil)
        nc.addObserver(self, selector: #selector(onBecameActive), name: UIScene.didActivateNotification, object: nil)
        nc.addObserver(self, selector: #selector(onBecameActive), name: UIApplication.willEnterForegroundNotification, object: nil)
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) { [weak self] in
            self?.performInitialCheckIfNeeded()
        }
    }

    private func installViewControllerHook() {
        guard let m1 = class_getInstanceMethod(UIViewController.self, #selector(UIViewController.viewDidAppear(_:))),
              let m2 = class_getInstanceMethod(UIViewController.self, #selector(UIViewController.wlcg_viewDidAppear(_:))) else { return }
        method_exchangeImplementations(m1, m2)
    }

    @objc private func onBecameActive() {
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            if !self.didInitialCheck {
                self.performInitialCheckIfNeeded()
            } else if !self.gateVisible {
                self.silentVerifyIfNeeded()
            }
        }
    }

    private func performInitialCheckIfNeeded() {
        guard !didInitialCheck else { return }
        guard currentScene() != nil else { return }
        didInitialCheck = true
        if let token = KC.read(kTokenKey), !token.isEmpty {
            showGate(status: "正在验证授权…", busy: true)
            verify(token: token, initial: true)
        } else {
            showGate(status: "请输入卡密激活使用", busy: false)
        }
    }

    private func silentVerifyIfNeeded() {
        guard let token = KC.read(kTokenKey), !token.isEmpty else {
            showGate(status: "请输入卡密激活使用", busy: false)
            return
        }
        verify(token: token, initial: false)
    }

    private func currentScene() -> UIWindowScene? {
        let scenes = UIApplication.shared.connectedScenes.compactMap { $0 as? UIWindowScene }
        if let active = scenes.first(where: { $0.activationState == .foregroundActive }) { return active }
        if let inactive = scenes.first(where: { $0.activationState == .foregroundInactive }) { return inactive }
        return scenes.first
    }

    private func ensureOverlayWindow() -> UIWindow? {
        if let window = overlayWindow { return window }
        guard let scene = currentScene() else { return nil }
        let window = UIWindow(windowScene: scene)
        window.backgroundColor = .systemGroupedBackground
        window.windowLevel = .alert + 10
        let vc = WLCardGateViewController()
        window.rootViewController = vc
        overlayWindow = window
        gateController = vc
        return window
    }

    private func showGate(status: String, busy: Bool) {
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
    }

    private func hideGate() {
        DispatchQueue.main.async { [weak self] in
            guard let self = self, let window = self.overlayWindow else { return }
            self.gateVisible = false
            self.busy = false
            window.isHidden = true
            if let scene = window.windowScene, let other = scene.windows.first(where: { $0 !== window && !$0.isHidden }) {
                other.makeKey()
            }
        }
    }

    func activate(_ raw: String) {
        guard !busy else { return }
        let code = raw.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !code.isEmpty else {
            DispatchQueue.main.async { [weak self] in
                self?.gateController?.update(status: "请输入卡密", busy: false)
            }
            return
        }
        busy = true
        DispatchQueue.main.async { [weak self] in
            self?.gateController?.update(status: "正在激活…", busy: true)
        }
        let version = (Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String) ?? "1.2.1"
        let body: [String: Any] = [
            "code": code,
            "device_id": deviceID,
            "device_name": UIDevice.current.name,
            "app_version": version
        ]
        post("/activate", body: body) { [weak self] result in
            guard let self = self else { return }
            DispatchQueue.main.async {
                self.busy = false
                switch result {
                case .failure:
                    self.gateController?.update(status: "网络异常，请检查网络后重试", busy: false)
                case .success(let reply):
                    guard let payload = self.verifiedPayload(reply) else {
                        self.gateController?.update(status: "授权校验失败（响应签名无效），请稍后重试", busy: false)
                        return
                    }
                    self.applyServerClock(payload)
                    if let ok = payload["ok"] as? Bool, ok {
                        if let token = payload["token"] as? String, !token.isEmpty {
                            KC.save(token, key: kTokenKey)
                        }
                        self.apply(payload)
                        self.hideGate()
                    } else {
                        self.gateController?.update(status: self.friendly(payload), busy: false)
                    }
                }
            }
        }
    }

    private func verify(token: String, initial: Bool) {
        post("/verify", body: ["token": token, "device_id": deviceID]) { [weak self] result in
            guard let self = self else { return }
            DispatchQueue.main.async {
                switch result {
                case .failure:
                    self.handleVerifyFailure(initial: initial)
                case .success(let reply):
                    guard let payload = self.verifiedPayload(reply) else {
                        KC.delete(kTokenKey)
                        self.showGate(status: "授权校验失败，请重新激活", busy: false)
                        return
                    }
                    self.applyServerClock(payload)
                    if let ok = payload["ok"] as? Bool, ok {
                        self.apply(payload)
                        self.hideGate()
                    } else {
                        let code = (payload["error"] as? String) ?? ""
                        if ["invalid_token", "revoked", "expired", "device_mismatch"].contains(code) {
                            KC.delete(kTokenKey)
                            UserDefaults.standard.removeObject(forKey: kExpiryKey)
                            let msg = (payload["message"] as? String) ?? "授权已失效，请重新激活"
                            self.showGate(status: msg, busy: false)
                        } else {
                            self.handleVerifyFailure(initial: initial)
                        }
                    }
                }
            }
        }
    }

    private func handleVerifyFailure(initial: Bool) {
        if cachedLicenseValid() {
            hideGate()
        } else {
            showGate(status: "暂时无法连接服务器校验授权，请检查网络后重试", busy: false)
        }
    }

    private func post(_ path: String, body: [String: Any], completion: @escaping (Result<[String: Any], Error>) -> Void) {
        guard let url = URL(string: kBaseURL + path) else {
            completion(.failure(URLError(.badURL)))
            return
        }
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.timeoutInterval = 15
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try? JSONSerialization.data(withJSONObject: body)
        URLSession.shared.dataTask(with: request) { data, _, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            guard let data = data,
                  let object = try? JSONSerialization.jsonObject(with: data),
                  let dict = object as? [String: Any] else {
                completion(.failure(URLError(.cannotParseResponse)))
                return
            }
            completion(.success(dict))
        }.resume()
    }

    private func decodeBase64URL(_ text: String) -> Data? {
        var value = text.replacingOccurrences(of: "-", with: "+").replacingOccurrences(of: "_", with: "/")
        while value.count % 4 != 0 { value.append("=") }
        return Data(base64Encoded: value)
    }

    private func verifiedPayload(_ reply: [String: Any]) -> [String: Any]? {
        guard let dataText = reply["data"] as? String,
              let sigText = reply["sig"] as? String,
              let raw = decodeBase64URL(dataText),
              let signature = decodeBase64URL(sigText),
              let keyBytes = decodeBase64URL(kPublicKey),
              let key = try? Curve25519.Signing.PublicKey(rawRepresentation: keyBytes) else { return nil }
        guard key.isValidSignature(signature, for: raw),
              let object = try? JSONSerialization.jsonObject(with: raw),
              let payload = object as? [String: Any] else { return nil }
        return payload
    }

    private var clockOffset: TimeInterval {
        get { UserDefaults.standard.double(forKey: kClockKey) }
        set { UserDefaults.standard.set(newValue, forKey: kClockKey) }
    }

    private func applyServerClock(_ payload: [String: Any]) {
        if let ts = payload["ts"] as? NSNumber {
            clockOffset = ts.doubleValue - Date().timeIntervalSince1970
        } else if let t = payload["time"] as? NSNumber {
            clockOffset = t.doubleValue - Date().timeIntervalSince1970
        }
    }

    private var currentDate: Date { Date().addingTimeInterval(clockOffset) }

    private func cachedLicenseValid() -> Bool {
        if let cached = UserDefaults.standard.object(forKey: kExpiryKey) as? Double {
            return Date(timeIntervalSince1970: cached) > currentDate
        }
        return false
    }

    private func apply(_ payload: [String: Any]) {
        if let number = payload["expires_at"] as? NSNumber {
            UserDefaults.standard.set(number.doubleValue, forKey: kExpiryKey)
        }
    }

    private func friendly(_ payload: [String: Any]) -> String {
        let code = (payload["error"] as? String) ?? ""
        switch code {
        case "invalid_code": return "卡密不存在，请检查是否输错"
        case "expired": return "该卡密在本设备上的有效期已结束"
        case "bound_other_device": return "该卡密已绑定其他设备，请联系客服解绑"
        case "rate_limited": return "尝试次数过多，请稍后再试"
        case "not_sold": return "该卡密尚未售出"
        case "card_busy": return "该卡密正在处理，请稍后再试"
        case "bad_request": return "卡密格式不正确，请重新输入"
        default: return (payload["message"] as? String) ?? "激活失败，请稍后重试"
        }
    }

    var deviceID: String {
        if let value = KC.read(kDeviceKey), !value.isEmpty { return value }
        let value = UUID().uuidString
        KC.save(value, key: kDeviceKey)
        return value
    }

    func handleViewControllerAppeared(_ vc: UIViewController) {
        let typeName = String(describing: type(of: vc))
        let navTitle = vc.navigationItem.title ?? ""
        if typeName.contains("AboutRoamControlView") || navTitle == "关于" || navTitle.hasPrefix("关于 ") {
            if let nav = vc.navigationController, nav.viewControllers.first != vc {
                nav.popViewController(animated: false)
            } else if vc.presentingViewController != nil {
                vc.dismiss(animated: false)
            }
            return
        }
        hideAboutElements(in: vc.view)
    }

    private func hideAboutElements(in root: UIView) {
        let label = root.accessibilityLabel ?? ""
        if label == "关于" || label.hasPrefix("关于 ") || label.hasPrefix("关于·") || label == "About" || label.hasPrefix("About ") {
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
    }
}

@_cdecl("WLCardGateInit")
public func WLCardGateInit() {
    if Thread.isMainThread {
        WLCardGate.shared.start()
    } else {
        DispatchQueue.main.async {
            WLCardGate.shared.start()
        }
    }
}
