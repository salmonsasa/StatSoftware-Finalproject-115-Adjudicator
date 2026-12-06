library(jsonlite)
Scenario <- fromJSON("Scenario.json")
htest_summary <- function(sc) {
  # 1. 選用的標準差：z 檢定用 sigma（已知），t 檢定用 s
  sd_used <- if (sc$test == "z") sc$sigma else sc$s

  # 2. 統計量
  se   <- sd_used / sqrt(sc$n)
  stat <- (sc$xbar - sc$mu0) / se
  df   <- sc$n - 1

  # 3. 分布函數（z 用常態、t 用 t 分布）
  cdf <- function(x) if (sc$test == "z") pnorm(x) else pt(x, df)
  qf  <- function(p) if (sc$test == "z") qnorm(p) else qt(p, df)

  # 4. 臨界值與 p 值（依 H1 方向）
  if (sc$h1 == "gt") {            # 右尾：mu > mu0
    crit   <- qf(1 - sc$alpha)
    p      <- 1 - cdf(stat)
    reject <- stat > crit
  } else if (sc$h1 == "lt") {     # 左尾：mu < mu0
    crit   <- qf(sc$alpha)        # 負數
    p      <- cdf(stat)
    reject <- stat < crit
  } else if (sc$h1 == "ne") {     # 雙尾：mu != mu0
    crit   <- qf(1 - sc$alpha / 2)  # 取正值，比較 |stat|
    p      <- 2 * (1 - cdf(abs(stat)))
    reject <- abs(stat) > crit
  }

  # 5. 結論
  conclusion <- if (reject) {
    "拒絕 H0：有足夠證據支持 H1"
  } else {
    "不拒絕 H0：沒有足夠證據拒絕 H0"
  }

  list(test = sc$test, h1 = sc$h1, alpha = sc$alpha,
       se = se, df = df, stat = stat, crit = crit, p = p,
       decision = if (reject) "reject" else "keep",
       conclusion = conclusion)
}

htest_summary(Scenario)