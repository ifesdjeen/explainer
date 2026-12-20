# Worked Example: Bootstrap and Decommission with Read/Write Placements

Excerpt from CEP-21, *Transactional Cluster Metadata* (Apache Cassandra), lightly edited. Read it next to [writing_style.md](writing_style.md).

## Bootstrap

Adding a new node to a cluster is decomposed into four logical operations.

1. Split the ranges containing the new node's tokens.
2. Assign the new node as a write replica for those ranges.
3. Assign the new node as a read replica for those ranges. At the same time, any node which was previously a replica, but which is ceasing to be, is removed as a read replica.
4. Finally, the node giving up the range stops acting as a write replica.

**Insight.** It may seem counterintuitive that A is being written to even after we've stopped reading from it. This is done in order to guarantee that by the time we stop writing to the node giving up the range, there is no coordinator that may attempt reading from it without learning about at least the epoch where it is not a part of a read set. In other words, we have to keep writing while there's any chance there might be a reader.

Moving on to the next step always requires a majority of participants (meaning the superset of nodes in pre-bootstrap and post-bootstrap states) to learn about the epoch in which the previous change is enacted.

Between steps 2 and 3, the new node performs bootstrap, streaming required data from peers. Only when bootstrap is successfully completed can step 3 be performed.

For example, if we start with (a subset of) a ring where node A has token 100, B has token 200 and C has token 300, and a single keyspace KS with RF=2, then both the read and write placements for KS will include:

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,B}
(100, 200]    : {B,C}     (100, 200]    : {B,C}
```

If we then decide to add a new node X with token 150, step 1 is to split the existing ranges containing 150 without changing any ownership. At this point, both the read and write placements will contain:

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,B}
(100, 150]    : {B,C}     (100, 150]    : {B,C}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

In step 2, the new node is added to the write groups for the ranges it is acquiring. After this step, only the write placement is modified, with the read placement unchanged:

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,B,X}
(100, 150]    : {B,C}     (100, 150]    : {B,C,X}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

Once X completes bootstrapping, step 3 can be executed, adding X to the corresponding read groups to replace nodes which are no longer going to serve reads for those ranges. At this point the read and write placements will contain:

```
Read Placements           Write Placements

(0, 100]      : {A,X}     (0, 100]      : {A,B,X}
(100, 150]    : {X,B}     (100, 150]    : {B,C,X}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

Finally, step 4 is performed, removing the write replicas that have been superseded by X.

```
Read Placements           Write Placements

(0, 100]      : {A,X}     (0, 100]      : {A,X}
(100, 150]    : {X,B}     (100, 150]    : {X,B}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

Currently, Cassandra does not automatically clean up unowned ranges after bootstrap, so C will still hold data for (100, 150] on disk even though it is no longer a replica for that range. This is an implementation detail which could be revisited, but is not planned at this time.

An attentive reader will already have noticed that such a multi-step process may get interrupted at any point. To avoid complex replay procedures and involved interplay with log truncation and snapshotting, cluster metadata simply holds pending states for any node to be executed. This way, if the node fails at any point of a multi-step process, all it needs to do is to get up-to-date with the latest version of the cluster metadata, and it will be able to safely continue it.

## Decommission

Reducing cluster size by decommissioning is conceptually just the inverse of expansion, again comprising four logical steps:

1. Assign the nodes taking over the leaving node's ranges as write replicas.
2. Assign the nodes taking over the ranges as read replicas, whilst at the same time removing the leaving node from the read replica groups.
3. Unify the read and write placements, removing the leaving node from the write groups.
4. Merge any contiguous ranges which now have identical replica groups.

Between steps 1 and 2, the leaving node performs unbootstrap, streaming its data to the peers which are taking over those ranges. Only after this is completed can the process move on to step 2.

As an illustration, to decommission the node X added in the bootstrap example, we start with the following identical read and write placements:

```
Read Placements           Write Placements

(0, 100]      : {A,X}     (0, 100]      : {A,X}
(100, 150]    : {X,B}     (100, 150]    : {X,B}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

The first step in the process adds the nodes which will be taking over ownership of the ranges currently held by X to the write placements. The read placements are unchanged.

```
Read Placements           Write Placements

(0, 100]      : {A,X}     (0, 100]      : {A,X,B}
(100, 150]    : {X,B}     (100, 150]    : {X,B,C}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

At this point X will unbootstrap, streaming its data to B and C as required. When this streaming is complete, step 2 of the process can be executed. This updates only the read placement, adding the new replicas and removing X.

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,X,B}
(100, 150]    : {B,C}     (100, 150]    : {X,B,C}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

Once complete, the write placements can be updated, removing X.

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,B}
(100, 150]    : {B,C}     (100, 150]    : {B,C}
(150, 200]    : {B,C}     (150, 200]    : {B,C}
```

Finally, contiguous ranges with identical replica groups can be merged. This is essentially an optimisation and isn't strictly necessary, but it is useful for now in maintaining the historical view of placement as a token ring segmented according to each node's assigned tokens. After merging, the read and write placements contain:

```
Read Placements           Write Placements

(0, 100]      : {A,B}     (0, 100]      : {A,B}
(100, 200]    : {B,C}     (100, 200]    : {B,C}
```

All operations which affect cluster membership and token ownership (remove/replace/assassinate node, move token, etc.) can be similarly decomposed into multiple steps which can be safely executed and made visible.
