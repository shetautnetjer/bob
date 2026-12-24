# Garment contact review

The implementation extends the Rattle evaluator with a single garment step.
See [cloth.md](docs/cloth.md) for the input contract and reproduction commands.

The first contact-only experiment left residual stretching after a collider
returned to rest. Optional tethering now relaxes the surface toward a supplied
rest state. The first scene test consumed the visible collision body. A
directly named body now stays in the scene and has a regression test.

The six cloth tests cover outward contact on both sides of a box, replay,
clearance and range, damping, drift, recovery, named body visibility and
invalid inputs. The optimized build skips proof checks. The separate fork
group generator expects a rotation pivot alias absent on the upstream base.
Its conflicting-arguments fixture fails on the unmodified release too.

Next tests should cover fast bending and cloth self-contact before extending
the operator to production movement.

Regression run on Linux with the optional CAD and browser dependencies: 342 passed, three Sculta-dependent checks skipped. The packed help matches its source.
