# Training Coordinator and Model Pool Management

## 1. Objective

Develop a training coordination system capable of executing multiple classifier training runs using different seed models and unique hyperparameter configurations.

The system must:
- Support multiple training instances.
- Select seed models from Best, Worst, and Random model pools.
- Allocate training instances using a weighted 50/30/20 distribution.
- Generate unique hyperparameter configurations for each base training instance.
- Execute multiple training runs while managing concurrency.
- Evaluate and rank completed models using one weighted numerical score.
- Retain the Top 10 Best, Top 10 Worst, and 10 Random models.
- Preserve training configurations and evaluation results for reproducibility.

---

## 2. Training Configuration

Add the following inputs to the training interface.

| Setting | Description | Constraint |
|---|---|---|
| Training Instances | Number of base training instances | Minimum 10 |
| Hyperparameter Variants | Number of unique hyperparameter configurations per base instance | Minimum 1 |
| Learning Rate | Learning rate used during training | Configurable |
| Batch Size | Number of samples per training batch | Configurable |
| Epochs | Maximum training epochs | Configurable |

### Training Instances

The Training Instances input represents the number of base training instances.

Requirements:
- Minimum value: 10.
- No divisibility constraint.
- Accept any integer greater than or equal to 10.
- This value determines how many seed-model selections will be made.

### Hyperparameter Variants

The Hyperparameter Variants input determines how many unique complete hyperparameter configurations will be generated for each base training instance.

The total number of training runs is:

`Total Training Runs = Training Instances × Hyperparameter Variants`

Example:

| Setting | Value |
|---|---:|
| Training Instances | 10 |
| Hyperparameter Variants | 2 |
| Total Training Runs | 20 |

---

## 3. Seed Model Pools

Maintain three independent model pools.

| Pool | Capacity | Description |
|---|---:|---|
| Best | 10 | Ten highest-scoring models |
| Worst | 10 | Ten lowest-scoring models |
| Random | 10 | Ten randomly retained eligible models |

### 3.1 Best Pool

- Contains the 10 highest-scoring accepted models.
- Sorted by overall score in descending order.
- A newly completed model is persisted only if it qualifies for the Top 10.
- The lowest-ranked model is displaced when a better candidate enters a full pool.

### 3.2 Worst Pool

- Contains the 10 lowest-scoring valid models.
- Sorted by overall score in ascending order.
- A newly completed model is persisted only if it qualifies for the Top 10.
- The highest-ranked model is displaced when a worse candidate enters a full pool.

### 3.3 Random Pool

The Random pool retains 10 randomly selected candidates that do not qualify for either Best or Worst.

Requirements:
1. Temporarily collect eligible candidates throughout the current training batch.
2. Exclude candidates retained in the Best or Worst pools.
3. Wait until all training runs in the batch have completed.
4. Randomly select 10 candidates from the eligible temporary candidates.
5. Persist the selected candidates in the Random pool.
6. Discard the remaining temporary candidates.
7. Do not use reservoir sampling.

The Random pool must contain only eligible completed models.

---

## 4. Seed Model Selection and Allocation

Every base training instance must select one seed model from one of the three pools.

Use the following allocation:

| Seed Source | Allocation |
|---|---:|
| Best | 50% |
| Worst | 30% |
| Random | 20% |
| **Total** | **100%** |

### 4.1 Allocation Rules

The percentages apply to the number of base training instances, not the total number of hyperparameter variants.

For every training batch:

1. Calculate the number of base instances assigned to each seed source.
2. Randomly select a seed model from the corresponding pool for each assigned instance.
3. Allow the same seed model to be selected multiple times.
4. Do not enforce unique seed-model selections.
5. Each base instance retains its selected seed model for all its hyperparameter variants.

### 4.2 Integer Allocation

Since the Training Instances input is not restricted to multiples of 10, use the largest-remainder method.

Steps:
1. Calculate each category's exact quota using its allocation percentage.
2. Assign the integer portions.
3. Distribute remaining instances to categories with the largest fractional remainders.
4. Ensure the final allocation always equals the requested Training Instances count.

Example with 11 base instances:

| Seed Source | Percentage | Instances |
|---|---:|---:|
| Best | 50% | 6 |
| Worst | 30% | 3 |
| Random | 20% | 2 |
| **Total** | **100%** | **11** |

### 4.3 Random Seed Selection

Seed-model selection within each category must be random.

For example, if five base instances are assigned to Best, each of those five instances independently selects a model from the Best pool.

The same model may be selected for multiple instances.

### 4.4 Pool Availability

The coordinator must validate that the required seed pools contain eligible models before starting training.

Do not silently substitute a model from another pool when a requested pool is empty. Report the unavailable pool and prevent an invalid training batch from starting.

---

## 5. Hyperparameter Variant Generation

A Hyperparameter Variant represents one unique combination of all configured hyperparameter values.

The variant is identified by the uniqueness of the complete hyperparameter configuration.

If any one hyperparameter value differs, the configuration is considered a different variant.

For now, the configurable hyperparameters are:

- Learning Rate
- Batch Size
- Epochs

The implementation must allow additional hyperparameters to be introduced later.

### 5.1 Variant Uniqueness

Two configurations are considered different variants if at least one hyperparameter value differs.

Example:

| Variant | Learning Rate | Batch Size | Epochs |
|---|---:|---:|---:|
| A | 0.001 | 16 | 30 |
| B | 0.002 | 16 | 30 |
| C | 0.001 | 32 | 30 |
| D | 0.001 | 16 | 50 |

All four configurations are unique variants.

A and B are different variants even though their only difference is the learning rate.

### 5.2 Generation Requirements

1. Generate the requested number of unique complete hyperparameter configurations for every base training instance.
2. Compare the complete configuration when checking uniqueness.
3. Do not treat individual hyperparameter values as independent variants.
4. Do not generate duplicate configurations within the same base training instance.
5. Each unique configuration produces one independent training run.
6. Store the complete hyperparameter configuration with its training result.
7. Keep the generation mechanism independent of the Trainer implementation.
8. Support additional hyperparameters without redesigning the variant generator.

### 5.3 Variant Independence

Every base training instance has its own selected seed model.

All variants belonging to that base instance use the same selected seed model but have different complete hyperparameter configurations.

Example:

Base Instance 1:
- Seed: Best Pool Model A
- Variant 1: Learning rate 0.001, batch size 16, epochs 30
- Variant 2: Learning rate 0.002, batch size 16, epochs 30

Base Instance 2:
- Seed: Worst Pool Model B
- Variant 1: Learning rate 0.001, batch size 32, epochs 30
- Variant 2: Learning rate 0.002, batch size 32, epochs 30

Each variant is an independent training run.

### 5.4 Total Training Runs

`Total Training Runs = Training Instances × Hyperparameter Variants`

Example:

| Seed Source | Base Instances | Variants per Instance | Total Runs |
|---|---:|---:|---:|
| Best | 5 | 2 | 10 |
| Worst | 3 | 2 | 6 |
| Random | 2 | 2 | 4 |
| **Total** | **10** | | **20** |

---

## 6. Training Execution

Each generated variant must execute as an independent training run.

Requirements:
- Each run receives its selected seed model.
- Each run receives its complete hyperparameter configuration.
- Each run maintains its own training state and metrics.
- Runs must not share mutable model weights or optimizer state.
- Manage execution concurrency through the Training Coordinator.
- Allow progress tracking for individual runs and the overall batch.
- Handle individual run failures without unnecessarily terminating unrelated runs.
- Support cooperative cancellation when the user stops training.

### 6.1 Train/Stop Behavior

The training button must toggle between Train and Stop.

When Stop is requested:
- Stop scheduling new training runs.
- Request cancellation of active runs.
- Allow active trainers to stop safely.
- Preserve already completed and valid results.
- Do not register incomplete or failed runs as eligible model candidates.
- Finalize the batch according to the completed results.

---

## 7. Model Evaluation and Scoring

Every successfully completed training run must be evaluated.

The system must calculate the metrics required for model comparison.

Recommended metrics:
- Macro F1
- Balanced Accuracy
- Minimum Class Recall
- Validation Loss
- Generalization Gap
- Per-class Precision
- Per-class Recall
- Confusion Matrix

### 7.1 Single Numerical Score

Every valid model must receive one weighted numerical score.

Do not use lexicographic ranking or multiple independent ranking criteria.

Proposed initial scoring weights:

| Metric | Weight |
|---|---:|
| Macro F1 | 40% |
| Balanced Accuracy | 25% |
| Minimum Class Recall | 20% |
| Validation Loss Score | 10% |
| Generalization Gap Score | 5% |
| **Total** | **100%** |

### 7.2 Metric Normalization

Higher-is-better metrics are normalized to 0–100:

`Metric Score = 100 × Metric Value`

For validation loss:

`Loss Score = 100 × exp(-Validation Loss / Loss Reference)`

For generalization gap:

`Gap Score = 100 × max(0, 1 - abs(Train Accuracy - Validation Accuracy) / Gap Reference)`

The references must be fixed within the scoring configuration so that model scores remain comparable.

The training accuracy used for generalization-gap calculation should be measured on a non-augmented, unbalanced training evaluation set to make it comparable with validation accuracy.

If comparable training metrics are unavailable, do not use the generalization gap in scoring.

### 7.3 Overall Score

`Overall Score = (0.40 × F1 Score) + (0.25 × Balanced Accuracy Score) + (0.20 × Minimum Recall Score) + (0.10 × Loss Score) + (0.05 × Gap Score)`

Requirements:
- Preserve full precision for ranking.
- Round only when displaying scores.
- Store the scoring configuration and version with every checkpoint.
- Invalid runs, including runs with non-finite evaluation metrics, must not enter any pool.
- Poor but valid models remain eligible for Worst and Random retention.

The weights and normalization references must remain configurable.

---

## 8. Best-Epoch Checkpointing and Early Stopping

Do not automatically save the final epoch as the model checkpoint.

Requirements:
- Monitor validation loss.
- Preserve the best-performing epoch checkpoint.
- Use early stopping to avoid unnecessary training.
- Suggested initial configuration:
  - Patience: 5 epochs.
  - Minimum improvement: 0.001.
- Save the best epoch's weights and corresponding evaluation metrics.
- Ensure the selected checkpoint is the one used for final model scoring and retention.

---

## 9. Checkpoint Storage

Every persisted model must include enough information to reproduce and identify its training run.

Store:
- Model weights.
- Model architecture/version.
- Class mapping.
- Complete hyperparameter configuration.
- Selected seed model identifier.
- Seed source (Best, Worst, or Random).
- Base training instance identifier.
- Hyperparameter variant identifier.
- Training run identifier.
- Dataset identity/version.
- Training and validation split identity.
- Evaluation metrics.
- Overall numerical score.
- Scoring configuration/version.
- Best epoch.
- Training completion status.
- Timestamp.

### 9.1 Warm-Start and Resume

Distinguish between:

**Warm-start**
- Load model weights from a selected seed model.
- Initialize a new optimizer.
- Start a new training run using the selected hyperparameters.

**Exact Resume**
- Restore model weights.
- Restore optimizer state.
- Restore scheduler state, if applicable.
- Restore epoch and other required training state.

Seed-based training instances should use Warm-start unless an explicit resume operation is requested.

---

## 10. Training Coordinator Responsibilities

The Training Coordinator is responsible for orchestration, not model training or metric calculation.

It must:

1. Read the training configuration.
2. Validate the requested number of training instances and variants.
3. Calculate the total training runs.
4. Allocate base instances across Best, Worst, and Random.
5. Randomly select a seed model for every base instance.
6. Generate unique hyperparameter configurations for every base instance.
7. Create and register all training runs.
8. Manage execution concurrency.
9. Track individual run progress.
10. Handle cancellation and failures.
11. Collect completed model candidates.
12. Evaluate candidate eligibility.
13. Coordinate model scoring and checkpoint retention.
14. Finalize the training batch and its results.

---

## 11. Component Separation

Keep the following responsibilities independent.

### Training Coordinator
- Orchestrates base instances and variants.
- Manages execution concurrency.
- Tracks batch and run progress.
- Handles cancellation and failures.

### Seed Selector
- Calculates the 50/30/20 allocation.
- Randomly selects seed models from the respective pools.
- Allows repeated seed selections.

### Hyperparameter Variant Generator
- Generates unique complete hyperparameter configurations.
- Checks configuration uniqueness.
- Supports future hyperparameter expansion.

### Trainer
- Executes one training run.
- Handles training, validation, and early stopping.
- Produces the best-epoch checkpoint and training metrics.

### Evaluator
- Calculates evaluation metrics.
- Calculates the overall numerical score.
- Determines candidate eligibility.

### Checkpoint Registry
- Manages Best, Worst, and Random pools.
- Maintains pool capacities.
- Handles candidate replacement and persistence.
- Stores model metadata and training configurations.

---

## 12. Training Interface

The training interface must provide:

### Configuration
- Training Instances input (minimum 10).
- Hyperparameter Variants input.
- Learning Rate configuration.
- Batch Size configuration.
- Epoch configuration.
- Train/Stop button.

### Progress Monitoring
- Overall batch progress.
- Total number of training runs.
- Completed runs.
- Active runs.
- Pending runs.
- Failed runs.
- Individual run progress.
- Current seed source and selected seed model.
- Current hyperparameter configuration.

### Results
Display completed training candidates with:
- Training run identifier.
- Base instance identifier.
- Variant identifier.
- Seed source.
- Seed model.
- Hyperparameter configuration.
- Best epoch.
- Macro F1.
- Balanced Accuracy.
- Minimum Class Recall.
- Validation Loss.
- Overall Score.
- Retention pool.

The UI must follow the project's existing QSS conventions. Widget appearance, themes, and behavior styling must remain controlled through QSS rather than hard-coded widget styling.

---

## 13. Important Dataset and Evaluation Constraints

- Use the same validation split and class mapping when comparing candidates in the same experiment.
- Do not balance or augment validation data.
- Do not use the test set for model selection or checkpoint ranking.
- Avoid data leakage between training and validation.
- When possible, split by recording/session rather than randomly splitting adjacent frames, to avoid near-duplicate frames appearing in both sets.
- Preserve the existing dataset manifest and annotation schema.
- Do not introduce unrelated dataset identity fields or image/annotation associations without an explicit requirement.

---

## 14. Example End-to-End Execution

Configuration:

| Setting | Value |
|---|---:|
| Training Instances | 10 |
| Hyperparameter Variants | 2 |
| Best Allocation | 50% |
| Worst Allocation | 30% |
| Random Allocation | 20% |
| Total Training Runs | 20 |

Execution:

1. Allocate 10 base instances:
   - 5 Best.
   - 3 Worst.
   - 2 Random.

2. Randomly select one seed model for each base instance.
   - Repeated selections are allowed.

3. Generate two unique complete hyperparameter configurations for each base instance.

4. Register 20 independent training runs.

5. Execute runs according to the configured concurrency limit.

6. Evaluate each completed run and calculate its overall numerical score.

7. Submit valid candidates to the checkpoint registry.

8. Update the Best and Worst pools whenever candidates qualify.

9. Temporarily collect eligible candidates for the Random pool.

10. After the batch finishes, randomly select up to 10 eligible candidates for the Random pool.

11. Persist selected checkpoints and discard unselected temporary candidates.

12. Present the final batch results and updated model pools.

---

## 15. Core Rules

1. Training Instances represent base instances, not actual training executions.
2. Minimum Training Instances is 10; there is no divisibility constraint.
3. Seed allocation is 50% Best, 30% Worst, and 20% Random.
4. Seed-source allocation is calculated at the base-instance level.
5. Seed-model selection is random and repeated selections are allowed.
6. Hyperparameter Variants represent unique complete hyperparameter configurations.
7. A difference in any hyperparameter value makes a configuration a different variant.
8. Every base instance generates the requested number of unique variants.
9. All variants of a base instance use the same selected seed model.
10. Total Training Runs equals Training Instances multiplied by Hyperparameter Variants.
11. Every training run is independent.
12. Every valid candidate receives one weighted numerical score.
13. Retain up to 10 Best, 10 Worst, and 10 Random models.
14. Random-pool selection happens only after all runs in the batch finish.
15. Preserve complete training metadata and hyperparameters for reproducibility.
16. Keep orchestration, seed selection, variant generation, training, evaluation, and checkpoint management separate.