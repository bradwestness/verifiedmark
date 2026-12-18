package fixtures

import "errors"

func Value(number int64) (int64, error) {
	if number < 0 {
		return number, errors.New("negative value")
	}
	return number, nil
}
