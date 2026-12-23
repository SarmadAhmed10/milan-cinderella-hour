# Step 7. The charts made with R (ggplot2).
#
#   charts/heartbeat.svg   residents home within the hour, for every minute of departure, both nights
#   charts/saturday.svg    when each neighbourhood is in the dark, Tuesday against Saturday
#
# Run from the folder scripts:  Rscript 07_charts.R

invisible(Sys.setlocale("LC_CTYPE", "en_US.UTF-8"))
.libPaths(c("../.rlib", .libPaths()))
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(tidyr)
  library(svglite)
})

data_dir <- "../data/processed"
fonts <- "../assets/fonts"
night <- "#0f1631"; tuesday <- "#f0762b"; saturday <- "#5a9cf2"; light <- "#ffd56b"
ink <- "#f6f2e7"; soft <- "#b9c1de"; faint <- "#39436f"
sans <- "Atkinson Hyperlegible Next"; semi <- "Atkinson Hyperlegible Next SemiBold"; mono <- "Atkinson Hyperlegible Mono"
systemfonts::register_font(sans, plain = file.path(fonts, "AtkinsonHyperlegibleNext-Regular.ttf"),
                           bold = file.path(fonts, "AtkinsonHyperlegibleNext-Bold.ttf"))
systemfonts::register_font(semi, plain = file.path(fonts, "AtkinsonHyperlegibleNext-SemiBold.ttf"))
systemfonts::register_font(mono, plain = file.path(fonts, "AtkinsonHyperlegibleMono-Regular.ttf"))

clock <- function(m) sprintf("%02d:%02d", (m %/% 60) %% 24, m %% 60)
base <- theme_minimal(base_family = sans, base_size = 9.5) +
  theme(plot.background = element_rect(fill = night, colour = NA), panel.background = element_rect(fill = night, colour = NA),
        panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = faint, linewidth = 0.3),
        axis.text = element_text(colour = soft, size = 9.5), axis.title = element_blank(),
        strip.text = element_text(colour = ink, family = semi, size = 12, hjust = 0), legend.position = "none",
        plot.margin = margin(6, 10, 4, 4))

save_both <- function(plot, name, width, height) {
  svglite(file.path("../charts", paste0(name, ".svg")), width = width, height = height, bg = night, fix_text_size = FALSE)
  print(plot); invisible(dev.off())
  ggsave(file.path("../charts", paste0(name, ".png")), plot, width = width, height = height, dpi = 160, bg = night, device = ragg::agg_png)
  cat("saved", name, "\n")
}

# ------------------------------------------------------------------ the heartbeat
city <- read.csv(file.path(data_dir, "city_by_minute.csv")) |>
  filter(minute >= 22 * 60) |>
  pivot_longer(c(tue, sat), names_to = "night", values_to = "share")
means <- city |>
  filter(minute >= 26 * 60, minute < 27 * 60) |>
  group_by(night) |>
  summarise(share = mean(share))

notes <- data.frame(
  minute = c(22 * 60 + 20, 26 * 60 + 47, 29 * 60 + 8), share = c(0.905, 0.345, 0.60),
  text = c("Until half past midnight, 98 residents\nin 100 are home within the hour",
           "After two, each night line leaves the Duomo\nevery half hour. Miss it and you wait: the city blinks.",
           "Buses and trams\nof the new day, then\nthe metro: 05:55, on\nSunday 06:15"))

# accessibility: the two colours are equally bright, so the lines also differ in width and carry their names
heartbeat <- ggplot(city, aes(minute, share)) +
  geom_line(data = ~ filter(.x, night == "sat"), colour = saturday, linewidth = 0.5, lineend = "round", linejoin = "round") +
  geom_line(data = ~ filter(.x, night == "tue"), colour = tuesday, linewidth = 1.25, lineend = "round", linejoin = "round") +
  geom_text(data = notes, aes(label = text), colour = ink, family = sans, size = 3.5, hjust = 0, lineheight = 1) +
  annotate("segment", x = 24 * 60 + 39, xend = 24 * 60 + 39, y = 0.25, yend = 1, colour = soft, linewidth = 0.45, linetype = "44") +
  annotate("text", x = 24 * 60 + 35, y = 0.29, label = "00:39, the last metro\nleaves the Duomo", colour = soft, family = sans, size = 3.3, hjust = 1, lineheight = 1) +
  annotate("text", x = 27 * 60 + 2, y = 0.862, label = "Saturday", colour = ink, family = semi, size = 4.2, hjust = 0) +
  annotate("segment", x = 26 * 60 + 49, xend = 26 * 60 + 59, y = 0.862, yend = 0.862, colour = saturday, linewidth = 0.8, lineend = "round") +
  annotate("text", x = 27 * 60 + 2, y = 0.42, label = "Tuesday", colour = ink, family = semi, size = 4.2, hjust = 0) +
  annotate("segment", x = 26 * 60 + 49, xend = 26 * 60 + 59, y = 0.42, yend = 0.42, colour = tuesday, linewidth = 2, lineend = "round") +
  scale_x_continuous(breaks = seq(22, 30) * 60, labels = clock, expand = expansion(mult = c(0.005, 0.01))) +
  scale_y_continuous(limits = c(0, 1), breaks = seq(0, 1, 0.25), labels = \(v) paste0(100 * v, "%"), expand = expansion(mult = c(0, 0.02))) +
  base + theme(axis.text.x = element_text(family = mono), panel.grid.major.x = element_blank())
save_both(heartbeat, "heartbeat", 12.08, 4.55)
print(means)

# ------------------------------------------------------------------ who Saturday saves
to_minute <- function(text) {
  parts <- strsplit(sub("after 06:00", "06:00", text), ":")
  sapply(parts, \(p) if (length(p) < 2) NA else { h <- as.integer(p[1]); (h + ifelse(h < 12, 24, 0)) * 60 + as.integer(p[2]) })
}
hoods <- read.csv(file.path(data_dir, "neighbourhoods.csv"), encoding = "UTF-8") |>
  filter(tue_kind == "goes dark") |>
  mutate(tue_from = to_minute(tue_last), tue_to = to_minute(tue_back), sat_from = to_minute(sat_last), sat_to = to_minute(sat_back),
         saved = sat_kind == "stays on",
         group = factor(ifelse(saved, "Saved on Saturday: 14 neighbourhoods", "In the dark on both nights: 24 neighbourhoods"),
                        levels = c("Saved on Saturday: 14 neighbourhoods", "In the dark on both nights: 24 neighbourhoods"))) |>
  arrange(group, tue_from, neighbourhood) |>
  group_by(group) |>
  mutate(row = row_number()) |>
  ungroup()

long <- bind_rows(
  hoods |> transmute(group, row, neighbourhood, residents, night = "tue", from = tue_from, to = tue_to, shift = 0.19),
  hoods |> filter(!saved) |> transmute(group, row, neighbourhood, residents, night = "sat", from = sat_from, to = sat_to, shift = -0.19))

edge <- 22 * 60                                            # the axis starts at 22:00; one bar starts earlier and says so
long <- mutate(long, from = pmax(from, edge))
hoods <- mutate(hoods, label = ifelse(tue_from < edge, paste0(neighbourhood, " (from ", tue_last, ")"), neighbourhood),
                people = ifelse(residents >= 1000, paste0(round(residents / 1000), "k"), "<1k"))
left <- levels(hoods$group)[1]
key <- data.frame(group = factor(left, levels(hoods$group)), row = c(16.6, 18.1), night = c("tue", "sat"),
                  text = c("In the dark on Tuesday night", "In the dark on Saturday night"))
how <- data.frame(group = factor(left, levels(hoods$group)), row = 21.6,
                  text = paste0("Each bar starts at the Cinderella hour, the last minute to leave the Duomo\n",
                                "and be home within the hour, and ends when that is possible again.\n",
                                "The time written is Tuesday's. Next to each name: residents, in thousands."))
start_x <- 19 * 60 + 58

saturday_chart <- ggplot(long) +
  geom_rect(data = how, aes(xmin = 16 * 60 + 50, xmax = 30 * 60 + 14, ymin = -24.6, ymax = -15.1), fill = night) +
  geom_segment(aes(x = from, xend = to, y = -row + shift, yend = -row + shift, colour = night), linewidth = 1.9, lineend = "butt") +
  geom_text(data = hoods, aes(x = start_x, y = -row, label = label), hjust = 1, colour = ink, family = sans, size = 3.2) +
  geom_text(data = hoods, aes(x = start_x + 33, y = -row, label = people), hjust = 1, colour = soft, family = mono, size = 2.75) +
  geom_text(data = filter(hoods, tue_from >= edge), aes(x = tue_from - 5, y = -row + 0.02, label = tue_last), hjust = 1, colour = soft, family = mono, size = 2.75) +
  geom_segment(data = key, aes(x = start_x - 175, xend = start_x - 140, y = -row, yend = -row, colour = night), linewidth = 1.9) +
  geom_text(data = key, aes(x = start_x - 130, y = -row, label = text), hjust = 0, colour = ink, family = sans, size = 3.4) +
  geom_text(data = how, aes(x = start_x - 175, y = -row, label = text), hjust = 0, vjust = 0.5, colour = soft, family = sans, size = 3.2, lineheight = 1.05) +
  scale_colour_manual(values = c(tue = tuesday, sat = saturday)) +
  scale_x_continuous(breaks = seq(22, 30, 2) * 60, labels = clock, limits = c(16 * 60 + 50, 30 * 60 + 14), expand = c(0, 0)) +
  scale_y_continuous(breaks = NULL, limits = c(-24.6, -0.4), expand = c(0, 0)) +
  facet_wrap(~group, nrow = 1) + coord_cartesian(clip = "off") +
  base + theme(axis.text.x = element_text(family = mono), panel.spacing.x = unit(16, "pt"), axis.text.x.bottom = element_text(margin = margin(t = 3)))
save_both(saturday_chart, "saturday", 12.08, 4.95)
