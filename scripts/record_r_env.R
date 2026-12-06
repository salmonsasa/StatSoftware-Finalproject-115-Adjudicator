# Record R version, RNG configuration, and sessionInfo() using relative paths only.
# Run from the repository root: Rscript scripts/record_r_env.R

suppressPackageStartupMessages({
  library(jsonlite)
})

if (!file.exists("renv.lock") || !file.exists("config/reproducibility.json")) {
  stop("請從專案根目錄執行此腳本（找不到 renv.lock 或 config/reproducibility.json）。")
}

cfg <- fromJSON("config/reproducibility.json")
seed <- cfg$rng$r$default_seed
draws <- 5L

set.seed(seed, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")
rng_kind <- RNGkind()
sample_vals <- rnorm(draws)

out_dir <- "docs"
if (!dir.exists(out_dir)) {
  dir.create(out_dir, recursive = TRUE)
}

out_path <- file.path(out_dir, "R_session_info.txt")
lines <- c(
  sprintf("Recorded at: %s", format(Sys.time(), "%Y-%m-%d %H:%M:%S %Z")),
  sprintf("R version: %s", R.version.string),
  sprintf("Platform: %s", R.version$platform),
  sprintf("Working directory (relative check OK): %s", basename(getwd())),
  sprintf("RNGkind: %s", paste(rng_kind, collapse = ", ")),
  sprintf("RNG demo (seed = %d, draws = %d, rnorm): %s",
          seed, draws, paste(sprintf("%.8f", sample_vals), collapse = ", ")),
  "",
  "--- sessionInfo() ---",
  capture.output(sessionInfo())
)

writeLines(lines, con = out_path, useBytes = FALSE)
cat(sprintf("Updated %s\n", out_path))
