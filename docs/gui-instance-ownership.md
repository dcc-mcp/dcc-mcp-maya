# GUI ownership and local panel registration

The normal GUI launcher reuses one dispatch-ready Maya and preserves its scene. It only calls `new_scene` after an explicit `--new-scene` or `replace_scene=True` request. A pending local process, unreadable inventory, an active launch claim, unsaved work reported for replacement, or ambiguous registrations block another launch. A named operator bootstrap still requests a fresh process for isolated fixtures.

## Read the current registration

For an embedded panel use the public in-process accessor.

```python
import dcc_mcp_maya

instance_id = dcc_mcp_maya.get_current_instance_id()
```

A result of `None` means no current confirmation. Keep the panel unbound and check again later. Do not start a second host, search for another row or use the foreground window. A complete UUID identifies this process's confirmed launch. The caller must still obtain its scoped session from Desktop or the standalone broker.

The sampler calls Core's [launch confirmation API](https://github.com/dcc-mcp/dcc-mcp-core/pull/3080) off the UI thread. It keeps one pending sample and accepts observations no older than two seconds. Stopping or replacing a sidecar invalidates the previous reader. Older Core builds keep their existing sidecar functionality and cannot bind a panel through this API.

The launch guard covers callers of the default Python GUI bootstrap. Direct executable launches and other software installers are outside this lock. Reuse an existing disposable fixture when possible and clean up only processes started by your test.
