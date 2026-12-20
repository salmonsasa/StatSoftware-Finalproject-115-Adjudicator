library(jsonlite)

compute_question <- function(sc) {
  num <- function(x) is.numeric(x) && length(x) == 1 && is.finite(x)
  fields <- strsplit("id who measure unit claim dec test h1 alpha mu0 n xbar sigma s", " ")[[1]]
  if (!setequal(setdiff(names(sc), "rumor_type"), fields)) stop("缺欄或夾帶答案")
  for (k in intersect(names(sc), c("id","who","measure","unit","claim","rumor_type","test","h1")))
    if (!is.character(sc[[k]]) || !nzchar(trimws(sc[[k]]))) stop(k, " 字串無效")
  if (!(sc$test %in% c("z","t")) || !(sc$h1 %in% c("lt","gt","ne")) ||
      !num(sc$alpha) || !(sc$alpha %in% c(.1,.05,.01))) stop("test/h1/alpha 無效")
  if (!num(sc$n) || !(sc$n %in% 4:200) || !num(sc$dec) || sc$dec < 0 ||
      sc$dec != floor(sc$dec)) stop("n/dec 無效")
  if (!num(sc$xbar) || !num(sc$mu0) || sc$xbar == sc$mu0 ||
      (sc$h1 == "gt" && sc$xbar < sc$mu0) ||
      (sc$h1 == "lt" && sc$xbar > sc$mu0)) stop("均值或方向無效")
  # 1. 選用的標準差：z 檢定用 sigma（已知），t 檢定用 s
  sd_used <- if (sc$test == "z") sc$sigma else sc$s

  if (!num(sd_used) || sd_used <= 0 || !is.null(if (sc$test == "z") sc$s else sc$sigma))
    stop("標準差無效")
  # 2. 統計量與自由度
  se   <- sd_used / sqrt(sc$n)
  stat <- (sc$xbar - sc$mu0) / se
  if (!num(se) || se <= 0 || !num(stat) || abs(stat) > 3.3 + 1e-12)
    stop("SE 無效或 |stat| 超過 3.3")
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

  cumulative <- 1 - sc$alpha / if (sc$h1 == "ne") 2 else 1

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
      cumulative   = cumulative,
      crit_cutoffs = crit_cutoffs,
      pdf_curve    = pdf_curve
    )
  )
}

questions <- fromJSON("data/questions.json", simplifyVector = FALSE)
if (!is.list(questions) || !is.null(names(questions)) || !length(questions)) stop("需要非空題目陣列")
computed <- lapply(seq_along(questions), function(i) {
  sc <- questions[[i]]
  if (!is.list(sc)) stop("第 ", i, " 題非物件")
  tryCatch(compute_question(sc), error=function(e)
    stop("第 ", i, " 題 ", sc$id, ": ", conditionMessage(e), call.=FALSE))
})
if (anyDuplicated(trimws(vapply(computed, "[[", "", "id")))) stop("重複 ID")

# 共用表：Z 格內為左累積機率，t 格內為單尾分位數。
probs <- c(.50,.75,.80,.85,.90,.95,.975,.99,.995,.999,.9995)
tables <- list(
  z = matrix(round(pnorm((0:349)/100), 4), nrow=35, byrow=TRUE),
  columns = probs,
  t = outer(1:199, probs, function(df, p) round(qt(p, df), 3))
)
json_out <- toJSON(
  list(questions= computed, tables=tables),
  auto_unbox = TRUE,
  pretty     = TRUE,
  digits     = 15,
  null       = "null"
)
args <- commandArgs(trailingOnly=TRUE)
dest <- if (length(args)) args[1] else "data/computed_questions.json"
tmp <- tempfile(tmpdir=dirname(dest))
writeLines(json_out, tmp, useBytes=TRUE)
if (!file.rename(tmp, dest)) stop("無法寫入結果")
