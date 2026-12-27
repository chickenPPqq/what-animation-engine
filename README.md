# WHAT Animation Engine

A Python and ModernGL toolkit for vertical 3D animation, based on [NoCodeHack Animation Engine](https://github.com/nocodehack/animation-engine).

## ## A robot meets a butterfly

![A turquoise robot follows a butterfly with its eyes and waves](docs/img/block-walk.gif)

Run the four-second silent example locally. The camera tracks the robot as it walks, turns its head, blinks, and waves.

Install Python 3.10 or newer and use a machine with OpenGL support. Run these commands from the repository root in PowerShell.

& .venv/Scripts/python.exe render_demo.py
```

Open `examples/block-walk/out/block-walk.mp4` for the 540 × 960 video at 30 fps. The renderer uses FFmpeg from PATH or the bundled imageio-ffmpeg executable.

## Customize the actor

Edit [the demo scene](examples/block-walk/scene.py) and replace the robot definition with this example.

```python
robot = BlockActor(shell=107, trim=101, stride=0.72, clearance=0.18)
```

The sample shader maps material 107 to coral and 101 to teal. Pass the distance traveled in world units to `robot.draw` along with its current position. Set `expression` to `focused`, `surprised`, or `happy`. Head turn and bank use radians. Animate `wave` from zero to one and back to lower the arm.

Run `python -m unittest discover -s tests` from an activated environment to check motion and geometry.

The stills go in `examples/block-walk/out/`. See [the scene API](engine/SCENE_API.md) and [the upstream documentation](https://github.com/nocodehack/animation-engine#readme) for rendering and other workflows.

## License

The engine is distributed under [Apache 2.0](LICENSE). Keep the upstream attribution in [NOTICE](NOTICE). See NOTICE for the separate license covering the bundled Fredoka font.
