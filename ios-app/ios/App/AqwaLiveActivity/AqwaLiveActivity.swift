import ActivityKit
import SwiftUI
import WidgetKit

@main
struct AqwaLiveActivityBundle: WidgetBundle {
    var body: some Widget {
        AqwaWorkoutLiveActivity()
    }
}

private enum AQ {
    static let bg = Color(red: 14 / 255, green: 15 / 255, blue: 18 / 255)
    static let red = Color(red: 229 / 255, green: 56 / 255, blue: 59 / 255)
    static let ink = Color.white
    static let mute = Color(red: 138 / 255, green: 144 / 255, blue: 156 / 255)
    static let track = Color.white.opacity(0.12)
}

/// What the Live Activity should show right now.
private enum Phase {
    case lifting
    case resting(ClosedRange<Date>)
    case restOver
}

private func phase(_ s: AqwaWorkoutAttributes.ContentState, stale: Bool) -> Phase {
    guard s.resting, let end = s.restEnd else { return .lifting }
    if stale || end <= Date() { return .restOver }
    let start = min(s.restStart ?? Date(), end.addingTimeInterval(-1))
    return .resting(start...end)
}

/// Big countdown, drawn by iOS itself, so it keeps running while the phone is locked.
private struct Countdown: View {
    let range: ClosedRange<Date>
    var size: CGFloat
    var body: some View {
        Text(timerInterval: range, countsDown: true)
            .font(.system(size: size, weight: .semibold, design: .default).monospacedDigit())
            .foregroundStyle(AQ.ink)
            .contentTransition(.numericText(countsDown: true))
    }
}

private struct Clock: View {
    let s: AqwaWorkoutAttributes.ContentState
    var body: some View {
        if let st = s.started, !s.paused {
            Text(st, style: .timer).monospacedDigit()
        } else if s.elapsed > 0 {
            Text(String(format: "%d:%02d", s.elapsed / 60, s.elapsed % 60)).monospacedDigit()
        }
    }
}

private struct Logo: View {
    var height: CGFloat = 12
    var body: some View {
        Image("StrenzLogo").resizable().scaledToFit().frame(height: height)
            .accessibilityLabel("STRENZ")
    }
}

// MARK: Lock Screen / banner

private struct LockView: View {
    let ctx: ActivityViewContext<AqwaWorkoutAttributes>

    var body: some View {
        let s = ctx.state
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 8) {
                Logo(height: 13)
                Spacer(minLength: 8)
                Text(ctx.attributes.name)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(AQ.mute)
                    .lineLimit(1)
            }
            switch phase(s, stale: ctx.isStale) {
            case .resting(let r):
                HStack(alignment: .lastTextBaseline, spacing: 12) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(s.restLabel.uppercased())
                            .font(.system(size: 11, weight: .semibold)).tracking(1.2)
                            .foregroundStyle(AQ.red)
                        Text(s.nextLine)
                            .font(.system(size: 15, weight: .semibold))
                            .foregroundStyle(AQ.ink)
                            .lineLimit(1).minimumScaleFactor(0.7)
                    }
                    Spacer(minLength: 4)
                    Countdown(range: r, size: 46)
                        .multilineTextAlignment(.trailing)
                        .frame(maxWidth: 130, alignment: .trailing)
                }
                ProgressView(timerInterval: r, countsDown: true) { EmptyView() } currentValueLabel: { EmptyView() }
                    .progressViewStyle(.linear)
                    .tint(AQ.red)
                    .frame(height: 4)
            case .restOver:
                HStack(alignment: .firstTextBaseline) {
                    Text(s.goLine)
                        .font(.system(size: 20, weight: .semibold))
                        .foregroundStyle(AQ.ink)
                        .lineLimit(1).minimumScaleFactor(0.7)
                    Spacer(minLength: 4)
                    Clock(s: s).font(.system(size: 15, weight: .medium)).foregroundStyle(AQ.mute)
                }
            case .lifting:
                HStack(alignment: .lastTextBaseline) {
                    VStack(alignment: .leading, spacing: 3) {
                        Text(s.exercise)
                            .font(.system(size: 20, weight: .semibold))
                            .foregroundStyle(AQ.ink)
                            .lineLimit(2).minimumScaleFactor(0.8)
                        Text(s.setLine)
                            .font(.system(size: 15, weight: .medium))
                            .foregroundStyle(AQ.mute)
                    }
                    Spacer(minLength: 4)
                    Clock(s: s).font(.system(size: 15, weight: .medium)).foregroundStyle(AQ.mute)
                }
            }
        }
        .padding(.horizontal, 18)
        .padding(.vertical, 16)
        .environment(\.layoutDirection, ctx.attributes.rtl ? .rightToLeft : .leftToRight)
    }
}

// MARK: Widget

struct AqwaWorkoutLiveActivity: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: AqwaWorkoutAttributes.self) { ctx in
            LockView(ctx: ctx)
                .activityBackgroundTint(AQ.bg)
                .activitySystemActionForegroundColor(AQ.ink)
        } dynamicIsland: { ctx in
            let s = ctx.state
            let p = phase(s, stale: ctx.isStale)
            let dir: LayoutDirection = ctx.attributes.rtl ? .rightToLeft : .leftToRight
            return DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    Logo(height: 12)
                        .padding(.leading, 6).padding(.top, 6)
                }
                DynamicIslandExpandedRegion(.trailing) {
                    Group {
                        if case .resting(let r) = p {
                            Countdown(range: r, size: 30)
                                .multilineTextAlignment(.trailing)
                                .frame(maxWidth: 100, alignment: .trailing)
                        } else {
                            Clock(s: s).font(.system(size: 15, weight: .medium)).foregroundStyle(AQ.mute)
                        }
                    }
                    .padding(.trailing, 6)
                }
                DynamicIslandExpandedRegion(.bottom) {
                    VStack(alignment: .leading, spacing: 6) {
                        switch p {
                        case .resting(let r):
                            Text(s.restLabel.uppercased())
                                .font(.system(size: 11, weight: .semibold)).tracking(1.2)
                                .foregroundStyle(AQ.red)
                            Text(s.nextLine)
                                .font(.system(size: 16, weight: .semibold)).foregroundStyle(AQ.ink).lineLimit(1)
                                .minimumScaleFactor(0.8)
                            ProgressView(timerInterval: r, countsDown: true) { EmptyView() } currentValueLabel: { EmptyView() }
                                .progressViewStyle(.linear).tint(AQ.red)
                        case .restOver:
                            Text(s.goLine)
                                .font(.system(size: 17, weight: .semibold)).foregroundStyle(AQ.ink).lineLimit(1)
                                .minimumScaleFactor(0.8)
                        case .lifting:
                            Text(s.exercise)
                                .font(.system(size: 17, weight: .semibold)).foregroundStyle(AQ.ink).lineLimit(1)
                                .minimumScaleFactor(0.8)
                            Text(s.setLine)
                                .font(.system(size: 14, weight: .medium)).foregroundStyle(AQ.mute)
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.horizontal, 6)
                    .environment(\.layoutDirection, dir)
                }
            } compactLeading: {
                if case .resting = p {
                    Image(systemName: "timer").foregroundStyle(AQ.red)
                } else {
                    Image(systemName: "dumbbell.fill").foregroundStyle(AQ.red)
                }
            } compactTrailing: {
                if case .resting(let r) = p {
                    Text(timerInterval: r, countsDown: true)
                        .monospacedDigit()
                        .multilineTextAlignment(.trailing)
                        .frame(width: 44)
                        .foregroundStyle(AQ.ink)
                } else {
                    Text(s.setShort).monospacedDigit().foregroundStyle(AQ.ink)
                }
            } minimal: {
                if case .resting(let r) = p {
                    Text(timerInterval: r, countsDown: true)
                        .monospacedDigit()
                        .font(.system(size: 12, weight: .semibold))
                        .multilineTextAlignment(.center)
                        .frame(width: 36)
                        .foregroundStyle(AQ.ink)
                } else {
                    Image(systemName: "dumbbell.fill").foregroundStyle(AQ.red)
                }
            }
            .keylineTint(AQ.red)
        }
    }
}
