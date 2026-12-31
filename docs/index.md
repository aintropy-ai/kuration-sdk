# Kuration SDK guide

Kuration takes raw recordings, keeps the parts worth training on, and saves them as files a model can load.

This guide follows four drone flights through the whole process:

1. [Sources](sources.md): where data can come from, and how Kuration pulls it in.
2. [Conversion](conversion.md): what Kuration does to each file format.
3. [Measured criteria](measured-criteria.md): what you can measure, and how to set a limit.
4. [Rejected footage](rejected-footage.md): what gets removed, and why.
5. [Final outputs](final-outputs.md): which files you get, and what is inside them.

The code continues from one page to the next, so run it in order.

## The sample data

Every page uses the same four flights from a public dataset on Hugging Face, [Synthetic UAV Flight Trajectories](https://huggingface.co/datasets/riotu-lab/Synthetic-UAV-Flight-Trajectories). Each flight is a CSV file with the drone's position, saved 10 times a second. The flights were made in a drone simulator.

Our goal is to keep only the footage where the drone moves at 1.5 meters per second or faster.

The dataset uses the Apache 2.0 licence. It comes from Nacar and others, [VECTOR: Velocity-Enhanced GRU Neural Network for Real-Time 3D UAV Trajectory Prediction](https://doi.org/10.3390/drones9010008), *Drones*, 2025.

## Install

```bash
pip install "kuration-sdk[hf,parquet,array]"
```

The names in brackets are optional parts. `hf` connects to Hugging Face, `parquet` reads Parquet files, and `array` reads HDF5 files.

Next: [Sources](sources.md)
