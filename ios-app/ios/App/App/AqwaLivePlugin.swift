import Foundation
import Capacitor
import ActivityKit

/// Lets the web app start, update and end the workout Live Activity.
/// JS: Capacitor.Plugins.AqwaLive.start({...}) / .update({...}) / .end()
@objc(AqwaLivePlugin)
public class AqwaLivePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "AqwaLivePlugin"
    public let jsName = "AqwaLive"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "update", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "end", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "launchTap", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "available", returnType: CAPPluginReturnPromise)
    ]

    /// The reminder that opened the app, once.
    @objc func launchTap(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            let id = Int(AppDelegate.launchTap ?? "") ?? 0
            AppDelegate.launchTap = nil
            call.resolve(["id": id])
        }
    }

    @objc func available(_ call: CAPPluginCall) {
        if #available(iOS 16.2, *) {
            call.resolve(["value": ActivityAuthorizationInfo().areActivitiesEnabled])
        } else {
            call.resolve(["value": false])
        }
    }

    @objc func start(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        let attrs = AqwaWorkoutAttributes(name: call.getString("name") ?? "Workout",
                                          rtl: call.getBool("rtl") ?? false)
        let state = Self.state(from: call)
        Task {
            // Only one workout at a time.
            for a in Activity<AqwaWorkoutAttributes>.activities {
                await a.end(nil, dismissalPolicy: .immediate)
            }
            do {
                _ = try Activity.request(attributes: attrs,
                                         content: ActivityContent(state: state, staleDate: state.resting ? state.restEnd : nil),
                                         pushType: nil)
                call.resolve()
            } catch {
                call.reject("Live Activity not started: \(error.localizedDescription)")
            }
        }
    }

    @objc func update(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        let state = Self.state(from: call)
        Task {
            for a in Activity<AqwaWorkoutAttributes>.activities {
                await a.update(ActivityContent(state: state, staleDate: state.resting ? state.restEnd : nil))
            }
            call.resolve()
        }
    }

    @objc func end(_ call: CAPPluginCall) {
        guard #available(iOS 16.2, *) else { call.resolve(); return }
        Task {
            for a in Activity<AqwaWorkoutAttributes>.activities {
                await a.end(nil, dismissalPolicy: .immediate)
            }
            call.resolve()
        }
    }

    private static func date(_ call: CAPPluginCall, _ key: String) -> Date? {
        guard let ms = call.getDouble(key), ms > 0 else { return nil }
        return Date(timeIntervalSince1970: ms / 1000)
    }

    private static func state(from call: CAPPluginCall) -> AqwaWorkoutAttributes.ContentState {
        let restEnd = date(call, "restEnd")
        return AqwaWorkoutAttributes.ContentState(
            exercise: call.getString("exercise") ?? "",
            setLine: call.getString("setLine") ?? "",
            setShort: call.getString("setShort") ?? "",
            resting: (call.getBool("resting") ?? false) && restEnd != nil,
            restStart: date(call, "restStart"),
            restEnd: restEnd,
            restLabel: call.getString("restLabel") ?? "Rest",
            nextLine: call.getString("nextLine") ?? "",
            goLine: call.getString("goLine") ?? "",
            started: date(call, "started"),
            paused: call.getBool("paused") ?? false,
            elapsed: call.getInt("elapsed") ?? 0
        )
    }
}

/// Registers the app's own plugins with Capacitor.
class AqwaBridgeViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(AqwaLivePlugin())
    }
}
