# otto-simulator

![otto-balance](https://github.com/szabolcsdombi/otto-simulator/assets/11232402/4f91bdd1-c552-4c7b-aed5-abfd349dfcbd)

A tiny robot on a table. Make it jump, dance, balance, turn and walk, or mix the moves and see what happens.

- [Play in the browser](https://szabolcsdombi.github.io/otto-simulator/)

[Otto](https://www.ottodiy.com/) is a small open source robot with two legs and four servos.
Every move is real physics, the motors only get target angles.

Built with [pygame-ce](https://github.com/pygame-community/pygame-ce), [moderngl](https://github.com/moderngl/moderngl) and [pgweb](https://github.com/szabolcsdombi/pgweb), the same code runs on desktop and in the browser.

The physics is [Bullet](https://github.com/bulletphysics/bullet3) built as a C++ extension, so a desktop install needs a C++ compiler.

```
pip install -r requirements.txt
python desktop.py
```

Play in the browser:

```
podman build . -t otto-simulator && podman run --rm -p 8000:80 otto-simulator
```

## Controls

Moves: hold the buttons or <kbd>1</kbd> - <kbd>6</kbd>, keys can be combined
Reset: <kbd>SPACE</kbd>
Menu: <kbd>ESCAPE</kbd>

## Simulation

The `ottosim` module has a Gym like interface, it runs without any rendering.

```py
import ottosim

env = ottosim.make('Otto-v0')
env.reset(seed=1)

for _ in range(300):
    env.step([0.0, -0.8, 0.0, 0.8])

print(env.time, env.bones())
```

## Modules

- [pygame-ce](https://github.com/pygame-community/pygame-ce)
- [pgweb](https://github.com/szabolcsdombi/pgweb)
- [moderngl](https://github.com/moderngl/moderngl)
- [bullet](https://github.com/bulletphysics/bullet3)
