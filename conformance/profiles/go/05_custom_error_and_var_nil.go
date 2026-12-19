package customerr

type LimitError struct {
	Code int64
}

func (e *LimitError) Error() string {
	return "limit exceeded"
}

func CheckLimit(value int64) (int64, error) {
	if value == 0 {
		var typedNil *LimitError
		return value, typedNil
	}
	if value < 0 {
		return value, &LimitError{Code: 1}
	}
	return value, nil
}
