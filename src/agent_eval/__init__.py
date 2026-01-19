"""
Agent Eval Framework

A production-grade evaluation and continuous improvement system for AI agents.
"""

from .dimensions import EvalDimension, DimensionScore, EvalResult
from .evaluator import AgentEvaluator, EvalConfig, TestCase
from .trainer import AgentTrainer, TrainingReport, train_all, quick_train
from .prompts import PromptOptimizer, PromptTemplate

__version__ = "0.1.0"

__all__ = [
    # Dimensions
    "EvalDimension",
    "DimensionScore",
    "EvalResult",
    # Evaluator
    "AgentEvaluator",
    "EvalConfig",
    "TestCase",
    # Trainer
    "AgentTrainer",
    "TrainingReport",
    "train_all",
    "quick_train",
    # Prompts
    "PromptOptimizer",
    "PromptTemplate",
]
