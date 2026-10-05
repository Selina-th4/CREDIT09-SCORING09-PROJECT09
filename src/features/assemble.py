from __future__ import annotations

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc

from src import config

ID = config.ID_COLUMN
# Column order of the assembled table. The first block contributes all its columns, the key and the label included;
# every other block contributes its columns after the key.
BLOCKS = ("application", "bureau", "bureau_balance", "previous", "installments", "pos", "card")


def assemble(blocks: dict, ids) -> pa.Table:
    # Key-aligned column concatenation: no join, no cast, no fill and no computation on any value.
    if set(blocks) != set(BLOCKS):
        raise ValueError("the assembly needs exactly the seven blocks")
    members = np.sort(np.asarray(ids, dtype=np.int64))
    if np.unique(members).size != members.size:
        raise ValueError("the member keys are not unique")
    names, columns = [], []
    for block in BLOCKS:
        table = blocks[block]
        if not table.column_names or table.column_names[0] != ID or table.schema.field(ID).type != pa.int64():
            raise ValueError(f"{block}: the first column must be the int64 key")
        if table.column(ID).null_count:
            raise ValueError(f"{block}: a key is missing")
        # Keys are unique once they equal the members, so the stable sort gives one total order.
        table = table.take(pc.sort_indices(table.column(ID)))
        if not np.array_equal(table.column(ID).to_numpy(), members):
            raise ValueError(f"{block}: keys differ from the members of the partition")
        start = 0 if block == BLOCKS[0] else 1
        names += table.column_names[start:]
        columns += [table.column(i) for i in range(start, table.num_columns)]
    if len(names) != len(set(names)):
        raise ValueError("a column name is repeated across blocks")
    return pa.Table.from_arrays(columns, names=names).combine_chunks()
