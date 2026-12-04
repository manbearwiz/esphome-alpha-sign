# Vendor reference material

These files come from Adaptive Micro Systems, the maker of Alpha and BetaBrite signs (acquired by TAPCO in 2019). They're kept here because they're hard to find now. **They are not covered by this repo's MIT license;** copyright stays with their owners.

| File | What it's good for |
|---|---|
| [Alpha.Sign.Communication.Protocol.PN.97088061.pdf](Alpha.Sign.Communication.Protocol.PN.97088061.pdf) | The protocol: packet format, every command, modes, colors, STRING and DOTS files. The source for everything in `src/alpha_sign/protocol.py`. |
| [M-Cables-Adapters-Interfaces.pdf](M-Cables-Adapters-Interfaces.pdf) | Cable and adapter pinouts, including the sign's RJ12 jack. |
| [Networking.Alpha.Signs.pn.97000112.pdf](Networking.Alpha.Signs.pn.97000112.pdf) | RS-485 networking of several signs. |
| [db9f-rj-12-pinout.png](db9f-rj-12-pinout.png) | DB9-female to RJ12 adapter wiring for a PC serial port. |
| [AlphaProtocolExampleNET/](AlphaProtocolExampleNET/) | Adaptive's C# example program (source only; the compiled binaries were removed). |

What actually works on an Alpha 220C, and the quirks the manuals don't mention, are in [../protocol-notes.md](../protocol-notes.md).
