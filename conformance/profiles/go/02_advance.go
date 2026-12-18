package fixtures

type Counter struct {
	Count int64
}

func (c *Counter) Advance() {
	if c.Count < 100 {
		c.Count++
	}
}
