from collections import defaultdict

OUTPUT_DIR = "./casim-csce614/zsim/outputs"
REPL_POLICIES = ["SRRIP", "TRRIP"]
PARSEC_BENCHMARKS = ["blackscholes", "fluidanimate"]
SPEC_BENCHMARKS = [
    "bzip2",
    "gcc",
    "mcf",
    "hmmer",
    "sjeng",
    "libquantum",
    "xalan",
    "cactusADM",
    "namd",
    "soplex",
    # "calculix",
    "lbm"
]
SUITES = ["PARSEC", "SPEC"]
LINES_PER_CODE_LI = 15
LINES_PER_CODE_L1D = 15
LINES_PER_CODE_L2D = 13
LINES_PER_CODE_L3D = 13
CACHES = {
    "I": {
        "STRIDE": LINES_PER_CODE_LI,
        "PARSEC_OFFSET": 50,
        "SPEC_OFFSET": 23,
    }
    # "1": {
    #     "STRIDE": LINES_PER_CODE_L1D,
    #     "PARSEC_OFFSET": 207,
    #     "SPEC_OFFSET": 39,
    # },
    # "2": {
    #     "STRIDE": LINES_PER_CODE_L2D,
    #     "PARSEC_OFFSET": 328,
    #     "SPEC_OFFSET": 55,
    # },
    # "3": {
    #     "STRIDE": LINES_PER_CODE_L3D,
    #     "PARSEC_OFFSET": 433,
    #     "SPEC_OFFSET": 69,
    # }
}
PARSEC_NUM_CORES = 4
SPEC_NUM_CORES = 1
LINES_PER_CORE = 9


def get_westmere_data(s, suite):
    """
        s: List<str>
    """

    core_data = {}
    n = 0

    if suite == "PARSEC":
        num_cores = PARSEC_NUM_CORES
    elif suite == "SPEC":
        num_cores = SPEC_NUM_CORES

    while n < num_cores:
        offset = n * LINES_PER_CORE + 2
        core_data[n] = {}

        for j in range(offset, offset + LINES_PER_CORE - 1):
            data_line = s[j]
            clean_data_line = data_line.split("#")
            data_point = clean_data_line[0].split(":")
            data_key = data_point[0].strip()
            data_val = int(data_point[1].strip())
            core_data[n][data_key] = data_val

        n += 1

    metrics = {
        "total_cycles": {
            "keys": ["cycles", "cCycles"],
            "val": 0
        },
        "total_instructions": {
            "keys": ["instrs"],
            "val": 0
        },
        "total_mispred_branches": {
            "keys": ["mispredBranches"],
            "val": 0
        },
        "total_cond_branches": {
            "keys": ["condBranches"],
            "val": 0
        },
    }

    for core in range(num_cores):
        for metric in metrics:
            for key in metrics[metric]["keys"]:
                metrics[metric]["val"] += core_data[core][key]

    usable_metrics = {
        "CPI":
            metrics["total_cycles"]["val"] /
        metrics["total_instructions"]["val"],
        "IPC":
            metrics["total_instructions"]["val"] /
        metrics["total_cycles"]["val"],
        "Total Instructions": metrics["total_instructions"]["val"]
    }

    return usable_metrics


def get_cache_metrics(s, suite, cache_stride, level):
    """
        s: List<str>
    """

    core_data = {}
    n = 0

    if suite == "PARSEC":
        num_cores = PARSEC_NUM_CORES
    elif suite == "SPEC":
        num_cores = SPEC_NUM_CORES
    else:
        raise Exception(
            f"[get_cache_metrics] Invalid suite {suite} expected PARSEC or SPEC")

    while n < num_cores:
        offset = n * cache_stride + 2
        core_data[n] = {}

        for j in range(offset, offset + LINES_PER_CORE - 1):
            data_line = s[j]
            clean_data_line = data_line.split("#")
            data_point = clean_data_line[0].split(":")
            data_key = data_point[0].strip()
            data_val = int(data_point[1].strip())
            core_data[n][data_key] = data_val

        n += 1

    metrics = {
        "total_hits": {
            "keys": ["fhGETS", "fhGETX"],
            "val": 0
        },
        "total_misses": {
            "keys": ["mGETS", "mGETXIM", "mGETXSM"],
            "val": 0
        },
        "total_reads": {
            "keys": ["fhGETS", "mGETS"],
            "val": 0
        },
        "total_writes": {
            "keys": ["fhGETX", "mGETXIM", "mGETXSM"],
            "val": 0
        },
        "total_read_misses": {
            "keys": ["mGETS"],
            "val": 0
        },
        "total_write_misses": {
            "keys": ["mGETXIM", "mGETXSM"],
            "val": 0
        },
    }

    for core in range(num_cores):
        for metric in metrics:
            for key in metrics[metric]["keys"]:
                metrics[metric]["val"] += core_data[core][key]

    usable_metrics = {
        "Overall Miss Rate":
            metrics["total_misses"]["val"] /
        (metrics["total_hits"]["val"] + metrics["total_misses"]["val"]),
        "Read Miss Rate":
            metrics["total_read_misses"]["val"] /
        metrics["total_reads"]["val"],
        "Write Miss Rate":
            metrics["total_write_misses"]["val"] /
        (metrics["total_writes"]["val"] if level != "I" else 1),
        "Total Misses": metrics["total_misses"]["val"]
    }

    return usable_metrics


def normalize_metrics(global_metrics):
    """
        metrics: Map<str, int>
    """
    max_metrics = defaultdict(lambda: -float("inf"))

    for benchmark in global_metrics:
        metrics = global_metrics[benchmark]
        for metric in metrics:
            max_metrics[metric] = max(max_metrics[metric], metrics[metric])

    # for benchmark in global_metrics:
    #     metrics = global_metrics[benchmark]
    #     for metric in metrics:
    #         metrics[metric] = metrics[metric] / max_metrics[metric]

    return max_metrics


def merge_dict_sum(dict1, dict2):
    result = dict1.copy()
    for k, v in dict2.items():
        result[k] = result.get(k, 0) + v
    return result


def parse_benchmark(suite, policy, output_dir):
    if suite == "PARSEC":
        benchmarks = PARSEC_BENCHMARKS
    elif suite == "SPEC":
        benchmarks = SPEC_BENCHMARKS
    else:
        raise Exception(
            f"[parse_benchmark] Invalid suite: expected SPEC or PARSEC, received {suite}")

    suite_metrics = {}
    for benchmark in benchmarks:
        if suite == "PARSEC":
            benchmark_dir = f"{output_dir}/{policy}/{benchmark}_8c_simlarge"
        else:
            benchmark_dir = f"{output_dir}/{policy}/{benchmark}"
        zsim_out = f"{benchmark_dir}/zsim.out"

        with open(zsim_out, "r") as f:
            s = f.read().split("\n")

        # The westmere data for all cores is between s[13] and s[85] (both inclusive)
        core_metrics = get_westmere_data(s[13:], suite)
        cache_metrics = {}
        for cache in CACHES:
            new_cache_metrics = get_cache_metrics(
                s[CACHES[cache][f"{suite}_OFFSET"]:], suite, CACHES[cache]["STRIDE"], cache)
            llc_misses = new_cache_metrics["Total Misses"]

            cache_metrics = merge_dict_sum(
                cache_metrics, new_cache_metrics)

        for metric in cache_metrics:
            cache_metrics[metric] /= len(CACHES)

        suite_metrics[benchmark] = core_metrics | cache_metrics
        suite_metrics[benchmark]["MPKI for LLC"] = (
            llc_misses / core_metrics["Total Instructions"]) * 1000

    return suite_metrics


if __name__ == "__main__":
    for policy in REPL_POLICIES:
        metric_out = f"{OUTPUT_DIR}/{policy}/results.csv"

        global_metrics = {}
        parsec_metrics = {}
        spec_metrics = {}

        parsec_metrics = parse_benchmark("PARSEC", policy, OUTPUT_DIR)
        spec_metrics = parse_benchmark("SPEC", policy, OUTPUT_DIR)

        global_metrics = {
            "PARSEC": parsec_metrics,
            "SPEC": spec_metrics
        }
        sum_metrics = {
            "PARSEC": defaultdict(lambda: 0),
            "SPEC": defaultdict(lambda: 0)
        }

        for suite in global_metrics:
            for benchmark in global_metrics[suite]:
                metrics = global_metrics[suite][benchmark]
                for metric in metrics:
                    sum_metrics[suite][metric] += metrics[metric]

        mean_metrics = {
            "PARSEC": {
                metric: sum_metrics["PARSEC"][metric] / len(PARSEC_BENCHMARKS) for metric in sum_metrics["PARSEC"]},
            "SPEC": {
                metric: sum_metrics["SPEC"][metric] / len(SPEC_BENCHMARKS) for metric in sum_metrics["SPEC"]}
        }

        max_metrics = {}
        for suite in SUITES:
            max_metrics[suite] = normalize_metrics(global_metrics[suite])

        with open(metric_out, "w") as f:
            for suite in global_metrics:
                f.write(f"Metrics for {suite} benchmarks\n\n")
                f.write("Benchmark,Metric,Value\n")

                for benchmark in global_metrics[suite]:
                    metrics = global_metrics[suite][benchmark]
                    for metric in metrics:
                        f.write(f"{benchmark},{metric},{metrics[metric]}\n")

                f.write("\n\n\n")

                # for metric in max_metrics[suite]:
                #     f.write(f"Max {metric}, {max_metrics[suite][metric]}\n")

                # f.write("\n\n\n")

                for metric in mean_metrics[suite]:
                    f.write(f"Mean {metric}, {mean_metrics[suite][metric]}\n")

                f.write("\n\n\n")
                f.write("\n\n\n")
