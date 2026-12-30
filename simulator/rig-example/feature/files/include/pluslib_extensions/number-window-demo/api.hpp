#pragma once
namespace pluslib_extensions::feature_number_window_demo {
class Window {
public:
    explicit Window(double threshold) : threshold_(threshold) {}
    void setEnabled(bool enabled) { enabled_ = enabled; }
    bool allows(double reading) const { return enabled_ && reading >= threshold_; }
private:
    double threshold_;
    bool enabled_ = false;
};
}
