package ambient

import "time"

func NowSeconds() int64 {
	return time.Now().Unix()
}
