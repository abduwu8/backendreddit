package cluster

// NodeStatus represents the lifecycle state of a cluster node (placeholder).
type NodeStatus string

const (
	NodeStatusUnknown NodeStatus = "unknown"
	NodeStatusActive  NodeStatus = "active"
	NodeStatusLeaving NodeStatus = "leaving"
)

// Node describes a participant in a future distributed vector cluster.
//
// This single-node build does not perform discovery, replication, or sharding.
// The type exists so later work can add:
//   - sharding by vector ID or metadata key
//   - replication and leader/replica roles
//   - node discovery and distributed search fan-out
type Node struct {
	NodeID  string
	Address string
	Status  NodeStatus
}

// LocalNode returns a placeholder descriptor for this process.
func LocalNode(nodeID, address string) Node {
	return Node{
		NodeID:  nodeID,
		Address: address,
		Status:  NodeStatusActive,
	}
}
