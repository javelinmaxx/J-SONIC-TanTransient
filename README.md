# Tan Transient Shaper

[Download Tan Transient Shaper](https://github.com/javelinmaxx/J-SONIC-TanTransient/releases/latest) · [Suite](https://github.com/javelinmaxx/J-SONIC-Processor-Suite) · [Build guide](https://github.com/javelinmaxx/J-SONIC-Processor-Suite/blob/master/docs/BUILDING.md)

**Build from this repository** with Git, Python 3.9+, CMake 3.22+ and the
platform dependencies in the build guide. Run `python3 bootstrap.py` (Windows:
`py -3 bootstrap.py`). This builds your local source as VST3 and, on macOS, AU.
It fetches the suite infrastructure without sibling plugins and prints the output
paths. Use `--suite-ref <commit>` to pin a suite revision or `--configure-only`
to skip compilation. Rerun after editing sources. The disposable checkout and
build files live under `build/bootstrap/`.

**Alternatively**, build this project in the suite at `projects/Tan`. The parent checkout provides
JUCE, shared DSP and UI components, and plugin versions. Run build commands from
the suite root.

```sh
git clone --recurse-submodules --shallow-submodules --depth 1 https://github.com/javelinmaxx/J-SONIC-Processor-Suite.git
cd J-SONIC-Processor-Suite
cmake -S projects/Tan -B build/Tan -DCMAKE_BUILD_TYPE=Release
cmake --build build/Tan --config Release --target Tan_VST3
```

Tan is a stereo-linked spectral transient designer for mono and stereo tracks. It reports 512 samples of latency (10.67 ms at 48 kHz). Its external key input accepts mono or stereo. Leave that bus disconnected to trigger from the main input.

![Tan editor](https://raw.githubusercontent.com/javelinmaxx/J-SONIC-Processor-Suite/master/docs/ui-refresh/Tan.png)

## Transient shape

Use **Audition** to hear the attacks picked up by the detector. Increase **Sensitivity** to pick up quieter changes. Set **Length** to choose the decay time of each onset envelope, then turn off Audition and balance **Attack** against **Sustain**. A quiet external key keeps the processor on its Sustain setting.

**Focus** at zero shapes all material. Turn left to favor concentrated tonal peaks or right to favor diffuse noise. The mask estimates local spectral concentration. It cannot reliably separate overlapping instruments or identify individual sound sources.

## Spectral weight and output

Low, Mid and High scale the shaping in dB below 250 Hz, from 250 Hz to 3 kHz, and above 3 kHz. At 0% the band is unchanged. At 200% the gain change doubles in dB, so high boosts can require substantial output trim. Mix blends with the latency-aligned input. Output sets final gain.

## Implementation and tests

A 512-point short-time Fourier transform advances by 128 samples. Positive magnitude changes relative to current energy trigger separate band envelopes. Both channels use the same gain per bin. Sine analysis and synthesis windows provide constant overlap-add at unity.

From the repository root run the following commands.

```sh
cmake -S projects/Tan -B build/Tan -DCMAKE_BUILD_TYPE=Release
cmake --build build/Tan --target Tan_VST3 TanTests
ctest --test-dir build/Tan -R TanProcessor --output-on-failure
```
