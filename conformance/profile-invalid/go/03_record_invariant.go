package fixtures

type Counter struct {
	Count int64
}

func (c *Counter) Clear() {
	c.Count = -1
}
