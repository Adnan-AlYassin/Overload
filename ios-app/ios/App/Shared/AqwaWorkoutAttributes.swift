import ActivityKit
import Foundation

/// Shared by the app (which starts and updates the Live Activity) and the
/// AqwaLiveActivity widget extension (which draws it). All texts arrive
/// already translated from the web app, so the widget never needs its own
/// translations.
struct AqwaWorkoutAttributes: ActivityAttributes {
    public struct ContentState: Codable, Hashable {
        /// Current exercise, e.g. "Leg Curls".
        var exercise: String
        /// e.g. "Set 2 of 4".
        var setLine: String
        /// Short form for the Dynamic Island, e.g. "2/4".
        var setShort: String
        /// True while the rest timer runs.
        var resting: Bool
        var restStart: Date?
        var restEnd: Date?
        /// e.g. "Rest".
        var restLabel: String
        /// Shown during rest, e.g. "Next: Leg Curls · Set 2".
        var nextLine: String
        /// Shown once rest is over, e.g. "Go: Leg Curls · Set 2".
        var goLine: String
        /// Workout clock start (already adjusted for pauses). Nil before the first set.
        var started: Date?
        var paused: Bool
        /// Elapsed seconds, used while paused.
        var elapsed: Int
    }

    /// Workout name, e.g. "Leg Day".
    var name: String
    /// True when the app is in Arabic.
    var rtl: Bool
}
