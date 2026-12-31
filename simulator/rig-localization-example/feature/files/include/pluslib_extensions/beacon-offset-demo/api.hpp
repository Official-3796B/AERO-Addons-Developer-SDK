#pragma once
namespace pluslib_extensions::feature_beacon_offset_demo {
class Beacon {
public:
    explicit Beacon(double offsetIn) : offset_(offsetIn) {}
    void enable() { active_ = true; }
    bool active() const { return active_; }
    // Correct an externally supplied x coordinate; never invent a measurement.
    double correctX(double estimatedX, double measuredX) const {
        return active_ ? measuredX + offset_ : estimatedX;
    }
private:
    double offset_;
    bool active_ = false;
};
}
