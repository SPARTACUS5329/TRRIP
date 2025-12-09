## Project Description
##### Paper Source:
*A TRRIP Down Memory Lane: Temperature-Based Re-Reference
Interval Prediction For Instruction Caching by Henry Kao et al.* (MICRO 2025)

##### Goal:
We implement the aforementioned paper in `zsim` as part of our term project for CSCE 614. It is a new cache replacement policy called TRRIP (Temperature Based Re-Reference Interval Prediction) which is specifically designed for instruction caches in mobile devices. We also compare our results of running SPEC and PARSEC benchmarks over TRRIP with the ones presented in the paper.

Mobile devices are known to run softwares with long main-loops resulting in a long re-reference interval between two consecutive executions of the same instruction. This is also true for instructions that occupy the maximum runtime in a program. Due to this long interval, small set-associative caches are not able to accommodate frequently executed instructions. They end up being replaced by new instructions which might not be executed in the near future.

The paper introduces the concept of **temperatures** for instructions *viz.* `hot`, `warm`, and `cold`. This temperature denotes the frequency of execution of a particular instruction. `Hot` refers to high frequency and `cold` refers to rarely executed. `Warm` is in between the two for which, the bounds can be decided by the programmer. The paper builds on the well known SRRIP (Static Re-Reference Interval Prediction) algorithm and makes a few improvements based on the temperature information.

This profile information of instructions allows to understand which lines to evict on replacement. Ideally,  hotter the line, more likely it is to be referenced soon. Therefore, it is more prudent to evict the cold lines first.

## Project Structure
```
├── benchmarks
├── tools
├── venv
└── zsim
	├── build
	├── configs
	├── misc
	├── outputs
	├── src
	└── tests
```

The directory structure is as mentioned above. The main folder is `zsim/src` where all the code is present. The program starts at `zsim/src/init.cpp` by reading an input config file and then proceeds to run a benchmark from the `benchmarks/` folder. The compilation instructions are given below.

## Implementation
The relevant file updates are as follows:
1. `init.cpp`:
	1. Generating global accessible temperature profiles
	2. Parsing the temperature profile to compute hot basic blocks
2. `rrip_repl.h`
	1. Implementing the TRRIP replacement policy with access to temperature profiles
3. `cache.cpp`
	1. Maintaining counts of each instruction execution in the global map
4. `trriprunscript`
	1. Can be used as `./trriprunscript <suite> <benchmark> <repl-policy>` to test a given configuration
5. `trripTest`
	1. Can be used as `./trripTest <suite> <policy>` to test all benchmarks in a given suite with a given policy (in this case only TRRIP)
6. `configs`
	1. All config files have been duplicated for `TRRIP` with an additional `temperatureFile` parameter (`./pc_profile.txt`)

## Workflow
1. Say we run `./trriprunscript SPEC bzip2 TRRIP`
2. The first step is to run `bzip2` with `SRRIP` to generate the temperature profile
3. This temperature profile is stored in `./pc_profile.txt`
4. The next step is to run `bzip2` with `TRRIP` where `./pc_profile.txt` is read and the `hot` basic blocks are computed

## Steps to run the program
##### 1. Unzip benchmarks files

```
zip -F benchmarks.zip --out single-benchmark.zip && unzip single-benchmark.zip && mkdir benchmarks/parsec-2.1/inputs/streamcluster
```

##### 2. Environemnt setup

To set up the Python environment for the first time, run the following commands.

```
$ python -m venv venv
$ source venv/bin/activate
$ pip install scons
```

Everytime you want to build or run zsim, you need to setup the environment variables first.

```
$ source venv/bin/activate
$ source setup_env
```

##### 3. Compile zsim

```
$ cd zsim
$ scons -j4
```

You need to compile the code each time you make a change.

##### 4. Run the test script
```
$ ./trriprunscript <suite> <benchmark> <policy>
```

**Suite:** `SPEC` or `PARSEC`
**Benchmarks:**
1. SPEC: bzip2, gcc, mcf, hmmer, sjeng, libquantum, xalancbmk, cactusADM, namd, soplex, calculix, lbm
2. PARSEC: blackschoels, bodytrack, canneal, fluidanimate, streamcluster, swaptions, x264

The outputs are stored in `/outputs/<policy>/<benchmark>`
###### For more information, check `zsim/README.md`
