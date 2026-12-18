package readings

import "strconv"

func Read(value int64) (int64, error) {
	if value == 0 {
		var denied *strconv.NumError
		return value, denied
	}
	return value, nil
}
