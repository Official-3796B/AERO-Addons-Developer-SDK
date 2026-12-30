;; Synthetic example. All public ABI parameters and return values are f64.
(module
  (func (export "scale") (param $value f64) (param $multiplier f64) (result f64)
    local.get $value
    local.get $multiplier
    f64.mul))
