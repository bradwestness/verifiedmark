package limit

func WithinLimit(value int64) bool {
	return value <= 7
}
