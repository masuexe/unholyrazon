# Unholy Razon licenses

Copyright (c) 2026 Unholy Razon Contributors

## 1. Project code

The [file list and license notice](src/LICENSE.txt) is part of this license
and ships as `LICENSE.txt` at the root of the PK3. Paths in its MPL list
are relative to `src/`.

| Code | License |
| --- | --- |
| Original gameplay files on the list, including DECORATE actors and ACS systems | [Mozilla Public License 2.0](src/licenses/MPL-2.0.txt) |
| Other project code in `src/`, `tools/` and `examples/`, including public addon headers and utilities | [MIT](src/licenses/MIT.txt) |
| Inherited code, third-party components and assets | See sections 2 and 3 |

The change starts with the revision introducing the file list. Earlier
copies distributed under MIT, including the MIT-covered parts of v4.1.0,
remain available under those terms. In mixed files outside the list, MIT
covers only Unholy Razon's original contributions.

If you distribute a modified MPL file, keep it under MPL and give recipients
access to its source. If you ship compiled ACS, tell recipients where to get
the matching source, including your changes. An independent addon can use
its own license when it calls the public API without copying MPL code.
Keep the MIT copyright and permission notice with copies or substantial
portions of MIT code.

For new original gameplay files, add the path to the list when introducing
the file. Check the origin of any imported code first. MPL obligations
follow covered code even if you move it into a different file.

---

## 2. Upstream and Third-Party Code

- **ACSUtils**: See the [MIT and Boost notices](src/licenses/ACSUtils.txt) for ACSUtils and ACS-X.
- **MM8BDM / CBM / Unholy Lineage Code**: Inherited core scripts and actor definitions derived from Mega Man 8-Bit Deathmatch (CutmanMike & MM8BDM team), Class Based Modification (CBM team), Unholy Classes & Bosses, and Unholy Classes & Bosses Unbound (v7b). These components retain their upstream terms. Community non-commercial sharing practices do not establish permission to relicense them.
- **Compatibility Shadows**: Bundled compatibility layers for UIX (RusselCS) and PingButton (Trillster) retain their respective original attributions.

---

## 3. Media Assets, Trademarks & Disclaimers

The project's MIT and MPL grants exclude graphics (sprites, textures, skins and HUD icons), audio (sound effects and music) and trademarks.

- **Disclaimer of Affiliation**:  
  Unholy Razon is an unofficial, non-commercial community project and is not endorsed by or affiliated with **Capcom**, CutmanMike / the **Mega Man 8-Bit Deathmatch team**, or the development teams of **Unholy Classes & Bosses** and **Unholy Unbound**.
- **Capcom Intellectual Property**:  
  *Mega Man* and all related characters, names, and indicia are registered trademarks of **Capcom Co., Ltd.**
- **Third-Party Commercial Assets**:  
  Visual and audio assets ported from external commercial games (such as *The Binding of Isaac*, *Kirby*, *Transformers: Convoy no Nazo*, *Castlevania*, and others) belong to their respective copyright holders.
- **Community Art and Audio**:  
  Custom sprites, skins, mugshots, and sound effects created by community contributors (such as Pegg, Dimpsy, Celebi, OrangeMario, YaRouSenPaiW, Esen, Laimu, and others) belong to their respective creators. For a full attribution roster, please consult [CREDITS.md](CREDITS.md).
