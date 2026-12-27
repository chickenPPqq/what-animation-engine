# WHAT Animation Engine

A Python and ModernGL toolkit for vertical 3D animation, based on [NoCodeHack Animation Engine](https://github.com/nocodehack/animation-engine).

## Block walk example

The six-part character demonstrates a distance-driven walk cycle. The example uses basic shapes and has no narration, captions, or music.

Install Python 3.10 or newer and use a machine with OpenGL support. Run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
& .venv/Scripts/python.exe -m pip install -r requirements.txt
& .venv/Scripts/python.exe -m engine still examples/block-walk --at 0.3 0.8 1.3
```

The stills go in `examples/block-walk/out/`. See [the scene API](engine/SCENE_API.md) and [the upstream documentation](https://github.com/nocodehack/animation-engine#readme) for rendering and other workflows.

## License

The engine is distributed under [Apache 2.0](LICENSE). Keep the upstream attribution in [NOTICE](NOTICE). See NOTICE for the separate license covering the bundled Fredoka font.
