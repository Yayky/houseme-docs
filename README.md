# HouseMe!

**Affordable smart housing from refurbished shipping containers.**
Group challenge 3 (Student Housing BV case), Fontys ICT, semester 1, block 3. November to
December 2026.

We made a 1:25 scale model of a student housing building out of 3D-printed containers, put sensor
nodes in it, and showed the live readings on a website. The servers run on Fontys EDUCloud behind a
firewall.

![The building](model/preview_iso.png)

## The team

| Topic | Who | Repository |
| --- | --- | --- |
| Intelligent Technologies: model, sensors, ESP32 boards | Kaloyan, Josip | [houseme-firmware](https://github.com/Yayky/houseme-firmware) |
| Network and Cloud: servers, MQTT broker, database | Joensley | [houseme-platform](https://github.com/Yayky/houseme-platform) |
| Cyber Security: firewall, network zones, security tests | Adam, Andrei | [houseme-security](https://github.com/Yayky/houseme-security) |
| Interactive Media: website and dashboard | Vivien | [houseme-web](https://github.com/Yayky/houseme-web) |

This repository holds the shared documents and the 3D model. Planning is on the
[project board](https://github.com/users/Yayky/projects/1).

## Where to start

The documents follow the ICT process. Read them in this order. Every Word file also has a PDF next
to it, which GitHub shows in the browser.

| Step | Document | What it is | By |
| --- | --- | --- | --- |
| 1. Analysis | [ANALYSIS.md](docs/1-analysis/ANALYSIS.md) | The problem, stakeholders, requirements (MoSCoW), risks | Group |
| 2. Design | [DESIGN.md](docs/2-design/DESIGN.md) | How it all works: every decision with its reason | Group |
| | [PRODUCT-FLOW.md](docs/2-design/PRODUCT-FLOW.md) | Flowcharts: one reading from sensor to screen, and more | Group |
| | [IT design document](docs/2-design/HouseMe!%20Design%20Document%20%E2%80%93%20Intelligent%20Technologies.pdf) | The model, wiring, firmware and test plan | Kaloyan, Josip |
| | [Server and network design](docs/2-design/HouseMe_Design_final.pdf) | Servers, firewall, database, message format | Group |
| 3. Realization | [REALIZATION-Josip.md](docs/3-realization/REALIZATION-Josip.md) | Common area and entrance nodes, the 3D model, the GitHub setup | Josip |
| | [Room 1 realization](docs/3-realization/) (Word) | The Room 1 sensor node | Kaloyan |
| | [Network security realization](docs/3-realization/RealizationDocAndrei.pdf) | The pfSense firewall setup | Andrei |
| 4. Validation | [Verification and validation](docs/4-validation/ValidationVerificationAdamAndreiJoensley.pdf) | Firewall and network tests with results | Adam, Andrei, Joensley |
| 5. Presentation | [Slides](docs/5-presentation/HouseMe_Presentation_v4.pptx), [teacher feedback](docs/5-presentation/STA-EN01%20Group%203%201.pdf) | The final presentation and the feedback form | Group |

## Folders

```
docs/
  1-analysis/             analysis, risk matrix, hardware list
  2-design/               design, product flow, IT design, server and network design
  3-realization/          what each of us built
  4-validation/           test reports
  5-presentation/         final slides and teacher feedback
  6-project-management/   group rules, GitHub guide
  7-reflection/           group reflections (week 4 and the end of the project)
  personal-josip/         Josip's orientation and personal reflections
model/                    the 3D model (Blender), renders and videos
  print/                  the printable parts, STEP files, assembly guide, test prints
electronics/              wiring diagrams
```

## The 3D model

- **Printable parts:** [`model/print/HouseMe.blend`](model/print/HouseMe.blend), every part also as a
  STEP file in [`model/print/cad/`](model/print/cad), and the
  [assembly guide](model/print/ASSEMBLY-GUIDE.pdf).
- **Test prints:** [`model/print/test-prints/`](model/print/test-prints) (the first five container
  attempts) and [`model/print/kaloyan-containers/`](model/print/kaloyan-containers).
- **Videos:** [the building turning](model/student_housing_rotation_environment.mp4) and
  [the electronics being put in](model/kit_assembly_electronics.mp4).
- **Where the sensors go:** nine views in [`model/electronics_views/`](model/electronics_views).
- **Website model:** the `.glb` files in [`model/`](model).

## The firmware

The code for the ESP32 boards is in its own repository:
[houseme-firmware](https://github.com/Yayky/houseme-firmware). Until 10 December 2026 it lived in
the `firmware/` folder here; the history moved with it.

## Not in this repository

Passwords, Wi-Fi keys and card numbers are never committed (requirement `M17`).
