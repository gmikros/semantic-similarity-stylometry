#!/usr/bin/env Rscript

# Archival I/O adaptation, 2026-09-24. Numerical computation is unchanged.
# Primary: full_reference includes securely authentic Hus De sacramento samples.
# exclude_de_sacramento is exploratory reference composition, not doubtful attribution.
# Restricted inputs and working copies must stay outside the public repository.
cli <- commandArgs(trailingOnly = TRUE)
if (length(cli) != 2L) {
  stop("Usage: Rscript run_latin_sensitivity.R PRIVATE_CORPUS_DIR NEW_PRIVATE_OUTPUT_DIR")
}
if (!dir.exists(cli[1])) stop("Private corpus directory does not exist.")
corpus_dir <- normalizePath(cli[1], winslash = "/", mustWork = TRUE)
if (file.exists(cli[2])) stop("Output path must not exist; choose a fresh private directory.")
output_parent <- normalizePath(dirname(cli[2]), winslash = "/", mustWork = TRUE)
output_name <- basename(cli[2])
if (output_name %in% c("", ".", "..")) stop("Invalid output directory name.")
output_dir <- file.path(output_parent, output_name)
script_arg <- grep("^--file=", commandArgs(trailingOnly = FALSE), value = TRUE)
script_dir <- dirname(normalizePath(sub("^--file=", "", script_arg[1]), winslash = "/"))
archive_root <- normalizePath(file.path(script_dir, "..", ".."), winslash = "/")
within <- function(path, parent) {
  path <- tolower(path); parent <- tolower(parent)
  identical(path, parent) || startsWith(path, paste0(parent, "/"))
}
if (within(output_dir, archive_root) || within(archive_root, output_dir) ||
    within(output_dir, corpus_dir) || within(corpus_dir, output_dir)) {
  stop("Output must be outside the archive and disjoint from the input directory.")
}
input_files <- list.files(corpus_dir, pattern = "\\.txt$", full.names = TRUE)
if (length(input_files) != 67L) stop("Expected 67 private samples; verify input hashes first.")

suppressMessages({
  if (!requireNamespace("stylo", quietly = TRUE)) {
    stop("Package 'stylo' is required.")
  }
  if (!requireNamespace("dendextend", quietly = TRUE)) {
    stop("Package 'dendextend' is required.")
  }
  library(stylo)
})

dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)
submission_figure_dir <- file.path(output_dir, "figures")
dir.create(submission_figure_dir, recursive = TRUE, showWarnings = FALSE)

mfw_values <- c(500L, 1000L, 1500L, 2000L)

author_from_name <- function(name) {
  if (grepl("^Andrew_Brod_", name)) return("Andrew of Brod")
  if (grepl("^Hus_", name)) return("Jan Hus")
  if (grepl("^Jakoubek_", name)) return("Jacobellus of Mies")
  if (grepl("^Nicholas_", name)) return("Nicholas of Dresden")
  if (grepl("^Petrus_de_Pulka_", name)) return("Peter of Pulkau")
  if (grepl("^Ortographia_", name)) return("Questioned")
  stop(paste("Unrecognized sample name:", name))
}

work_from_name <- function(name) {
  sub("_[0-9]+$", "", name)
}

prepare_variant <- function(exclude_de_sacramento) {
  label <- if (exclude_de_sacramento) "exclude_de_sacramento" else "full_reference"
  variant_dir <- file.path(output_dir, paste0("corpus_", label))
  if (dir.exists(variant_dir)) unlink(variant_dir, recursive = TRUE, force = TRUE)
  dir.create(variant_dir, recursive = TRUE, showWarnings = FALSE)

  files <- list.files(corpus_dir, pattern = "\\.txt$", full.names = TRUE)
  if (exclude_de_sacramento) {
    files <- files[!grepl("^Hus_De_sacramento_", basename(files))]
  }
  copied <- file.copy(files, variant_dir, overwrite = TRUE)
  if (!all(copied)) stop(paste("Failed to prepare corpus variant:", label))
  list(label = label, corpus_dir = variant_dir)
}

run_stylo <- function(variant, mfw) {
  run_dir <- file.path(output_dir, "stylo_runs", variant$label, paste0("mfw_", mfw))
  dir.create(run_dir, recursive = TRUE, showWarnings = FALSE)
  old_wd <- getwd()
  setwd(run_dir)
  on.exit(setwd(old_wd), add = TRUE)

  result <- stylo(
    gui = FALSE,
    corpus.dir = variant$corpus_dir,
    corpus.lang = "Latin",
    analyzed.features = "w",
    ngram.size = 1,
    mfw.min = mfw,
    mfw.max = mfw,
    mfw.incr = 0,
    culling.min = 0,
    culling.max = 0,
    distance.measure = "wurzburg",
    analysis.type = "CA",
    linkage = "ward.D",
    write.png.file = FALSE,
    display.on.screen = FALSE
  )

  distances <- as.matrix(result$distance.table)
  write.csv(
    data.frame(sample = rownames(distances), distances, check.names = FALSE),
    file.path(output_dir, paste0("distance_", variant$label, "_", mfw, "mfw.csv")),
    row.names = FALSE
  )
  distances
}

summarize_run <- function(distances, variant_label, mfw) {
  samples <- rownames(distances)
  authors <- vapply(samples, author_from_name, character(1))
  works <- vapply(samples, work_from_name, character(1))
  questioned <- which(authors == "Questioned")
  references <- which(authors != "Questioned")

  neighbour_rows <- list()
  group_rows <- list()

  for (q_index in questioned) {
    q_name <- samples[q_index]
    ordered_refs <- references[order(distances[q_index, references])]
    nearest_five <- ordered_refs[seq_len(min(5, length(ordered_refs)))]
    nearest_authors <- authors[nearest_five]

    neighbour_rows[[length(neighbour_rows) + 1L]] <- data.frame(
      variant = variant_label,
      mfw = mfw,
      questioned_sample = q_name,
      nearest_sample = samples[ordered_refs[1]],
      nearest_author = authors[ordered_refs[1]],
      nearest_distance = distances[q_index, ordered_refs[1]],
      top5_samples = paste(samples[nearest_five], collapse = "; "),
      top5_authors = paste(nearest_authors, collapse = "; "),
      top5_same_author_count = max(table(nearest_authors)),
      stringsAsFactors = FALSE
    )

    for (author in sort(unique(authors[references]))) {
      author_indices <- references[authors[references] == author]
      group_rows[[length(group_rows) + 1L]] <- data.frame(
        variant = variant_label,
        mfw = mfw,
        questioned_sample = q_name,
        reference_author = author,
        n_reference_samples = length(author_indices),
        mean_distance = mean(distances[q_index, author_indices]),
        median_distance = median(distances[q_index, author_indices]),
        minimum_distance = min(distances[q_index, author_indices]),
        stringsAsFactors = FALSE
      )
    }
  }

  reference_distances <- distances[references, references, drop = FALSE]
  reference_authors <- authors[references]
  lower <- lower.tri(reference_distances)
  author_pairs <- outer(reference_authors, reference_authors, "==")
  mean_within <- mean(reference_distances[lower & author_pairs])
  mean_between <- mean(reference_distances[lower & !author_pairs])

  list(
    neighbours = do.call(rbind, neighbour_rows),
    groups = do.call(rbind, group_rows),
    geometry = data.frame(
      variant = variant_label,
      mfw = mfw,
      n_samples = length(samples),
      n_reference_samples = length(references),
      mean_within_author = mean_within,
      mean_between_author = mean_between,
      separation_ratio = mean_between / mean_within,
      stringsAsFactors = FALSE
    ),
    distances = distances
  )
}

variants <- list(prepare_variant(FALSE), prepare_variant(TRUE))
runs <- list()
neighbour_tables <- list()
group_tables <- list()
geometry_tables <- list()

for (variant in variants) {
  for (mfw in mfw_values) {
    cat(sprintf("Running %s at %d MFW\n", variant$label, mfw))
    distances <- run_stylo(variant, mfw)
    summary <- summarize_run(distances, variant$label, mfw)
    key <- paste(variant$label, mfw, sep = "::")
    runs[[key]] <- summary$distances
    neighbour_tables[[key]] <- summary$neighbours
    group_tables[[key]] <- summary$groups
    geometry_tables[[key]] <- summary$geometry
  }
}

neighbours <- do.call(rbind, neighbour_tables)
groups <- do.call(rbind, group_tables)
geometry <- do.call(rbind, geometry_tables)

write.csv(neighbours, file.path(output_dir, "questioned_neighbours.csv"), row.names = FALSE)
write.csv(groups, file.path(output_dir, "questioned_author_distances.csv"), row.names = FALSE)
write.csv(geometry, file.path(output_dir, "reference_geometry.csv"), row.names = FALSE)

agreement_rows <- list()
turnover_rows <- list()

for (variant in variants) {
  variant_label <- variant$label
  for (i in seq_along(mfw_values)) {
    for (j in seq_along(mfw_values)) {
      if (j <= i) next
      mfw_a <- mfw_values[i]
      mfw_b <- mfw_values[j]
      matrix_a <- runs[[paste(variant_label, mfw_a, sep = "::")]]
      matrix_b <- runs[[paste(variant_label, mfw_b, sep = "::")]]
      common <- intersect(rownames(matrix_a), rownames(matrix_b))
      vector_a <- matrix_a[common, common][lower.tri(matrix_a[common, common])]
      vector_b <- matrix_b[common, common][lower.tri(matrix_b[common, common])]
      agreement_rows[[length(agreement_rows) + 1L]] <- data.frame(
        variant = variant_label,
        mfw_a = mfw_a,
        mfw_b = mfw_b,
        pearson = cor(vector_a, vector_b, method = "pearson"),
        spearman = cor(vector_a, vector_b, method = "spearman"),
        stringsAsFactors = FALSE
      )
    }
  }

  matrix_1000 <- runs[[paste(variant_label, 1000L, sep = "::")]]
  matrix_2000 <- runs[[paste(variant_label, 2000L, sep = "::")]]
  questioned_names <- grep("^Ortographia_", rownames(matrix_1000), value = TRUE)
  reference_names <- setdiff(rownames(matrix_1000), questioned_names)

  for (q_name in questioned_names) {
    top_1000 <- head(reference_names[order(matrix_1000[q_name, reference_names])], 5)
    top_2000 <- head(reference_names[order(matrix_2000[q_name, reference_names])], 5)
    overlap <- length(intersect(top_1000, top_2000))
    turnover_rows[[length(turnover_rows) + 1L]] <- data.frame(
      variant = variant_label,
      questioned_sample = q_name,
      top5_overlap_count = overlap,
      top5_jaccard = overlap / length(union(top_1000, top_2000)),
      distance_rank_spearman = cor(
        matrix_1000[q_name, reference_names],
        matrix_2000[q_name, reference_names],
        method = "spearman"
      ),
      stringsAsFactors = FALSE
    )
  }
}

agreement <- do.call(rbind, agreement_rows)
turnover <- do.call(rbind, turnover_rows)
write.csv(agreement, file.path(output_dir, "matrix_agreement.csv"), row.names = FALSE)
write.csv(turnover, file.path(output_dir, "questioned_neighbourhood_turnover.csv"), row.names = FALSE)

cluster_members <- function(tree, node) {
  if (node < 0) return(-node)
  c(
    cluster_members(tree, tree$merge[node, 1]),
    cluster_members(tree, tree$merge[node, 2])
  )
}

cluster_rows <- list()
for (variant in variants) {
  variant_label <- variant$label
  for (mfw in mfw_values) {
    distances <- runs[[paste(variant_label, mfw, sep = "::")]]
    tree <- hclust(as.dist(distances), method = "ward.D")
    questioned_indices <- grep("^Ortographia_", tree$labels)

    questioned_merge <- NA_integer_
    for (merge_index in seq_len(nrow(tree$merge))) {
      members <- cluster_members(tree, merge_index)
      if (all(questioned_indices %in% members)) {
        questioned_merge <- merge_index
        break
      }
    }
    parent_merge <- which(
      tree$merge[, 1] == questioned_merge |
        tree$merge[, 2] == questioned_merge
    )[1]
    sibling_node <- if (tree$merge[parent_merge, 1] == questioned_merge) {
      tree$merge[parent_merge, 2]
    } else {
      tree$merge[parent_merge, 1]
    }
    sibling_samples <- tree$labels[cluster_members(tree, sibling_node)]
    sibling_authors <- vapply(sibling_samples, author_from_name, character(1))
    composition <- sort(table(sibling_authors), decreasing = TRUE)

    cluster_rows[[length(cluster_rows) + 1L]] <- data.frame(
      variant = variant_label,
      mfw = mfw,
      questioned_pair_merge_height = tree$height[questioned_merge],
      external_attachment_height = tree$height[parent_merge],
      sibling_n = length(sibling_samples),
      sibling_composition = paste(
        paste(names(composition), as.integer(composition), sep = "="),
        collapse = "; "
      ),
      sibling_samples = paste(sibling_samples, collapse = "; "),
      stringsAsFactors = FALSE
    )
  }
}
cluster_attachment <- do.call(rbind, cluster_rows)
write.csv(
  cluster_attachment,
  file.path(output_dir, "questioned_cluster_attachment.csv"),
  row.names = FALSE
)

# Compact paper table: nearest author and the mean-distance margin between
# Nicholas of Dresden and Jan Hus. Positive margins mean that Hus is closer.
paper_rows <- list()
for (variant_label in vapply(variants, function(x) x$label, character(1))) {
  for (mfw in mfw_values) {
    neighbour_subset <- neighbours[
      neighbours$variant == variant_label & neighbours$mfw == mfw,
    ]
    group_subset <- groups[groups$variant == variant_label & groups$mfw == mfw, ]
    for (q_name in neighbour_subset$questioned_sample) {
      q_neighbour <- neighbour_subset[
        neighbour_subset$questioned_sample == q_name,
      ]
      q_groups <- group_subset[group_subset$questioned_sample == q_name, ]
      hus_mean <- q_groups$mean_distance[q_groups$reference_author == "Jan Hus"]
      nicholas_mean <- q_groups$mean_distance[
        q_groups$reference_author == "Nicholas of Dresden"
      ]
      paper_rows[[length(paper_rows) + 1L]] <- data.frame(
        variant = variant_label,
        mfw = mfw,
        questioned_sample = q_name,
        nearest_author = q_neighbour$nearest_author,
        nearest_sample = q_neighbour$nearest_sample,
        hus_mean_distance = hus_mean,
        nicholas_mean_distance = nicholas_mean,
        hus_closer_margin = nicholas_mean - hus_mean,
        stringsAsFactors = FALSE
      )
    }
  }
}
paper_table <- do.call(rbind, paper_rows)
write.csv(paper_table, file.path(output_dir, "paper_sensitivity_table.csv"), row.names = FALSE)

short_sample_label <- function(name) {
  index <- sub("^.*_([0-9]+)$", "\\1", name)
  if (grepl("^Andrew_Brod_", name)) return(paste0("AB-", index))
  if (grepl("^Hus_Responsiones_ad_Palec_", name)) return(paste0("H-RP-", index))
  if (grepl("^Hus_De_sacramento_", name)) return(paste0("H-DS-", index))
  if (grepl("^Jakoubek_De_cerimoniis_", name)) return(paste0("JM-", index))
  if (grepl("^Nicholas_Apologia_", name)) return(paste0("ND-A-", index))
  if (grepl("^Nicholas_Contra_Gallum_", name)) return(paste0("ND-CG-", index))
  if (grepl("^Nicholas_Nisi_manducaveritis_", name)) return(paste0("ND-NM-", index))
  if (grepl("^Petrus_de_Pulka_", name)) return(paste0("PP-", index))
  if (grepl("^Ortographia_", name)) return(paste0("Q-", index))
  name
}

questioned_parent_info <- function(tree) {
  questioned_indices <- grep("^Ortographia_", tree$labels)
  questioned_merge <- NA_integer_
  for (merge_index in seq_len(nrow(tree$merge))) {
    members <- cluster_members(tree, merge_index)
    if (all(questioned_indices %in% members)) {
      questioned_merge <- merge_index
      break
    }
  }
  parent_merge <- which(
    tree$merge[, 1] == questioned_merge |
      tree$merge[, 2] == questioned_merge
  )[1]
  sibling_node <- if (tree$merge[parent_merge, 1] == questioned_merge) {
    tree$merge[parent_merge, 2]
  } else {
    tree$merge[parent_merge, 1]
  }
  list(
    parent_merge = parent_merge,
    parent_members = cluster_members(tree, parent_merge),
    sibling_members = cluster_members(tree, sibling_node),
    height = tree$height[parent_merge]
  )
}

plot_latin_panel <- function(distances, mfw, panel_label) {
  tree <- hclust(as.dist(distances), method = "ward.D")
  branch <- questioned_parent_info(tree)
  dend <- as.dendrogram(tree)
  original_order <- labels(dend)
  author_order <- vapply(original_order, author_from_name, character(1))
  colors <- c(
    "Andrew of Brod" = "#707780",
    "Jan Hus" = "#2F6B9A",
    "Jacobellus of Mies" = "#707780",
    "Nicholas of Dresden" = "#D97706",
    "Peter of Pulkau" = "#707780",
    "Questioned" = "#B42318"
  )
  dend <- dendextend::set(dend, "branches_col", "#9AA1AA")
  dendextend::labels_colors(dend) <- unname(colors[author_order])
  dendextend::labels_cex(dend) <- 0.50
  dend <- dendextend::assign_values_to_leaves_nodePar(
    dend,
    value = ifelse(author_order == "Questioned", 2, 1),
    nodePar = "lab.font"
  )
  dend <- dendextend::set(
    dend,
    "labels",
    vapply(original_order, short_sample_label, character(1))
  )

  sibling_names <- tree$labels[branch$sibling_members]
  sibling_authors <- vapply(sibling_names, author_from_name, character(1))
  composition <- sort(table(sibling_authors), decreasing = TRUE)
  dominant_author <- names(composition)[1]
  highlight <- if (dominant_author == "Jan Hus") colors["Jan Hus"] else colors["Nicholas of Dresden"]
  callout <- if (mfw == 1000L) {
    "Q + 7 Hus Responsiones"
  } else {
    "Q + 14 Nicholas"
  }

  par(mar = c(5.8, 4.0, 3.1, 0.8))
  plot(
    dend,
    main = paste0(panel_label, "  ", format(mfw, big.mark = ","), " MFW"),
    ylab = if (mfw == 1000L) "Ward.D height" else "",
    xlab = "",
    leaflab = "perpendicular",
    cex.main = 1.0,
    cex.lab = 0.75,
    cex.axis = 0.70,
    lwd = 0.8
  )
  leaf_positions <- match(branch$parent_members, tree$order)
  x_left <- min(leaf_positions) - 0.45
  x_right <- max(leaf_positions) + 0.45
  rect(
    x_left,
    0,
    x_right,
    branch$height * 1.025,
    border = highlight,
    lwd = 2.2,
    lty = 2
  )
  text(
    mean(c(x_left, x_right)),
    branch$height * 1.075,
    labels = callout,
    col = highlight,
    font = 2,
    cex = 0.78
  )
}

draw_latin_figure <- function() {
  old_par <- par(no.readonly = TRUE)
  on.exit(par(old_par), add = TRUE)
  layout(matrix(c(1, 2), nrow = 1))
  par(
    family = "sans",
    fg = "#20242A",
    col.axis = "#20242A",
    col.lab = "#20242A"
  )
  plot_latin_panel(runs[["full_reference::1000"]], 1000L, "(a)")
  plot_latin_panel(runs[["full_reference::2000"]], 2000L, "(b)")
}

figure_png <- file.path(submission_figure_dir, "Fig8_latin_dendrograms.png")
png(figure_png, width = 3900, height = 2150, res = 360, bg = "white")
draw_latin_figure()
dev.off()

pdf(
  file.path(output_dir, "Fig8_latin_dendrograms_vector.pdf"),
  width = 10.83,
  height = 5.97,
  useDingbats = FALSE
)
draw_latin_figure()
dev.off()

capture.output(sessionInfo(), file = file.path(output_dir, "sessionInfo.txt"))

cat("Wrote Latin-corpus sensitivity outputs to", output_dir, "\n")
