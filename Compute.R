library(jsonlite)

compute_question <- function(sc) {
  # 1. 選用的標準差：z 檢定用 sigma（已知），t 檢定用 s
  sd_used <- if (sc$test == "z") sc$sigma else sc$s

  # 2. 統計量與自由度
  se   <- sd_used / sqrt(sc$n)
  stat <- (sc$xbar - sc$mu0) / se
  df   <- sc$n - 1L

  # 3. 分布函數（z 用常態、t 用 t 分布）
  cdf <- function(x) if (sc$test == "z") pnorm(x) else pt(x, df)
  qf  <- function(p) if (sc$test == "z") qnorm(p) else qt(p, df)
  pdf <- function(x) if (sc$test == "z") dnorm(x) else dt(x, df)

  # 4. 臨界值、p 值與拒絕域切點（依 H1 方向）
  if (sc$h1 == "gt") {            # 右尾：mu > mu0
    crit         <- qf(1 - sc$alpha)
    p            <- 1 - cdf(stat)
    reject       <- stat > crit
    crit_cutoffs <- list(crit)
  } else if (sc$h1 == "lt") {     # 左尾：mu < mu0
    crit         <- qf(sc$alpha)
    p            <- cdf(stat)
    reject       <- stat < crit
    crit_cutoffs <- list(crit)
  } else if (sc$h1 == "ne") {     # 雙尾：mu != mu0
    crit         <- qf(1 - sc$alpha / 2)
    p            <- 2 * (1 - cdf(abs(stat)))
    reject       <- abs(stat) > crit
    crit_cutoffs <- list(-crit, crit)
  } else {
    stop(paste("Unsupported h1:", sc$h1))
  }

  # 5. 結論
  decision <- if (reject) "reject" else "keep"
  conclusion <- if (reject) {
    "拒絕 H0：有足夠證據支持 H1"
  } else {
    "不拒絕 H0：沒有足夠證據拒絕 H0"
  }

  # 6. 查表資料 lookup_table
  two_tailed <- (sc$h1 == "ne")
  if (sc$test == "z") {
    z_cents       <- as.integer(round(abs(stat) * 100))
    z_abs_rounded <- z_cents / 100
    row_vals      <- seq(0.0, 3.4, by = 0.1)
    col_vals      <- seq(0.00, 0.09, by = 0.01)
    row_labels    <- sprintf("%.1f", row_vals)
    col_labels    <- sprintf(".%02d", 0:9)

    upper_tail_matrix <- outer(
      row_vals,
      col_vals,
      function(r, c) round(1 - pnorm(r + c), 4)
    )

    target_row_idx    <- z_cents %/% 10L
    target_col_idx    <- z_cents %% 10L
    target_one_tail_p <- upper_tail_matrix[target_row_idx + 1L, target_col_idx + 1L]
    target_p          <- if (two_tailed) round(2 * target_one_tail_p, 4) else target_one_tail_p

    lookup_table <- list(
      type              = "z",
      two_tailed        = two_tailed,
      z_abs_rounded     = z_abs_rounded,
      row_labels        = row_labels,
      col_labels        = col_labels,
      upper_tail_matrix = upper_tail_matrix,
      target_row_idx    = target_row_idx,
      target_col_idx    = target_col_idx,
      target_one_tail_p = target_one_tail_p,
      target_p          = target_p
    )
  } else {
    t_abs_rounded <- round(abs(stat), 2)
    ref_probs     <- c(0.30, 0.25, 0.20, 0.15, 0.10, 0.05, 0.025, 0.01, 0.005, 0.0025, 0.001, 0.0005, 0.0001)
    ref_ts        <- sort(unique(round(qt(1 - ref_probs, df), 2)))
    ref_ts        <- ref_ts[abs(ref_ts - t_abs_rounded) >= 0.03]
    if (length(ref_ts) > 12L) {
      ref_ts <- ref_ts[seq_len(12L)]
    }
    all_ts <- sort(c(ref_ts, t_abs_rounded))

    target_one_tail_p <- round(1 - pt(abs(stat), df), 4)
    target_two_tail_p <- round(2 * (1 - pt(abs(stat), df)), 4)
    target_p          <- if (two_tailed) target_two_tail_p else target_one_tail_p

    rows <- lapply(all_ts, function(tv) {
      is_tgt <- abs(tv - t_abs_rounded) < 1e-9
      list(
        t_abs      = tv,
        p_one_tail = if (is_tgt) target_one_tail_p else round(1 - pt(tv, df), 4),
        p_two_tail = if (is_tgt) target_two_tail_p else round(2 * (1 - pt(tv, df)), 4),
        is_target  = is_tgt
      )
    })

    lookup_table <- list(
      type              = "t",
      df                = df,
      two_tailed        = two_tailed,
      t_abs_rounded     = t_abs_rounded,
      rows              = rows,
      target_one_tail_p = target_one_tail_p,
      target_p          = target_p
    )
  }

  # 7. 機率密度曲線 pdf_curve (161 點)
  x_min  <- min(-4, floor(min(stat, -abs(crit)) - 0.5))
  x_max  <- max(4, ceiling(max(stat, abs(crit)) + 0.5))
  xs     <- seq(x_min, x_max, length.out = 161L)
  ys     <- pdf(xs)
  points <- lapply(seq_along(xs), function(i) {
    list(x = xs[i], y = ys[i])
  })

  pdf_curve <- list(
    x_min        = x_min,
    x_max        = x_max,
    points       = points,
    crit_cutoffs = crit_cutoffs,
    stat         = stat
  )

  # 8. 保留原題目欄位並附加計算結果
  c(
    sc,
    list(
      se           = se,
      df           = df,
      stat         = stat,
      crit         = crit,
      p            = p,
      decision     = decision,
      conclusion   = conclusion,
      lookup_table = lookup_table,
      pdf_curve    = pdf_curve
    )
  )
}

questions <- fromJSON("data/questions.json", simplifyDataFrame = FALSE)
computed  <- lapply(questions, compute_question)

json_out <- toJSON(
  computed,
  auto_unbox = TRUE,
  pretty     = TRUE,
  digits     = 6,
  null       = "null"
)
writeLines(json_out, "data/computed_questions.json", useBytes = TRUE)
cat("Generated data/computed_questions.json for", length(computed), "questions.\n")
