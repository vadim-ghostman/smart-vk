"use client";

import { useState } from "react";
import { useForm, useFieldArray } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import {
  useCreateTestBank,
  useOrganizations,
  useCurrentUser,
} from "../../hooks/api";
import { Button } from "../ui/Button";
import { Input } from "../ui/Input";
import { Card, CardContent, CardHeader } from "../ui/Card";
import { LoadingSpinner } from "../LoadingSpinner";
import { Plus, Trash2, ChevronDown, ChevronUp } from "lucide-react";

const choiceSchema = yup.object({
  choice_label: yup.string().required("Choice label is required"),
  choice_text: yup.string().required("Choice text is required"),
  is_correct: yup.boolean().default(false),
});

const questionSchema = yup.object({
  question_order: yup.number().required("Question order is required"),
  type: yup
    .string()
    .oneOf(["single_choice", "multiple_choice", "text"])
    .default("single_choice"),
  prompt: yup.string().required("Question prompt is required"),
  points: yup.number().min(0).required("Points are required"),
  choices: yup
    .array()
    .of(choiceSchema)
    .min(1, "At least one choice is required"),
});

const schema = yup.object({
  subject: yup.string().required("Subject is required"),
  title: yup.string().required("Title is required"),
  version: yup.number().min(1).default(1),
  status: yup.string().oneOf(["draft", "active", "archived"]).default("draft"),
  organization_id: yup.string().required("Organization is required"),
  questions: yup
    .array()
    .of(questionSchema)
    .min(1, "At least one question is required"),
});

type FormData = yup.InferType<typeof schema>;

interface CreateTestFormProps {
  onSuccess?: () => void;
  onCancel?: () => void;
}

export default function CreateTestForm({
  onSuccess,
  onCancel,
}: CreateTestFormProps) {
  const { data: organizations, isLoading: orgsLoading } = useOrganizations();
  const { data: currentUser } = useCurrentUser();
  const createTestMutation = useCreateTestBank();

  const {
    register,
    handleSubmit,
    control,
    formState: { errors },
    watch,
  } = useForm<FormData>({
    resolver: yupResolver(schema),
    defaultValues: {
      version: 1,
      status: "draft",
      questions: [
        {
          question_order: 1,
          type: "single_choice",
          prompt: "",
          points: 1,
          choices: [
            { choice_label: "A", choice_text: "", is_correct: false },
            { choice_label: "B", choice_text: "", is_correct: false },
          ],
        },
      ],
    },
  });

  const {
    fields: questionFields,
    append: appendQuestion,
    remove: removeQuestion,
  } = useFieldArray({
    control,
    name: "questions",
  });

  const [expandedQuestions, setExpandedQuestions] = useState<Set<number>>(
    new Set([0]),
  );

  const toggleQuestionExpansion = (index: number) => {
    const newExpanded = new Set(expandedQuestions);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedQuestions(newExpanded);
  };

  const addQuestion = () => {
    const newOrder = questionFields.length + 1;
    appendQuestion({
      question_order: newOrder,
      type: "single_choice",
      prompt: "",
      points: 1,
      choices: [
        { choice_label: "A", choice_text: "", is_correct: false },
        { choice_label: "B", choice_text: "", is_correct: false },
      ],
    });
    setExpandedQuestions((prev) => new Set([...prev, newOrder - 1]));
  };

  const onSubmit = async (data: FormData) => {
    if (!currentUser) {
      alert("User not authenticated");
      return;
    }

    try {
      await createTestMutation.mutateAsync({
        ...data,
        owner_user_id: currentUser.id,
      });
      onSuccess?.();
    } catch (error) {
      console.error("Failed to create test:", error);
    }
  };

  if (orgsLoading) {
    return <LoadingSpinner />;
  }

  return (
    <Card>
      <CardHeader>
        <h2 className="text-xl font-semibold">Create New Test</h2>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
          {/* Basic Test Information */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Subject *
              </label>
              <Input
                {...register("subject")}
                placeholder="e.g., Mathematics, Programming"
                error={errors.subject?.message}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Title *
              </label>
              <Input
                {...register("title")}
                placeholder="e.g., Basic Algebra Test"
                error={errors.title?.message}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Version
              </label>
              <Input
                type="number"
                {...register("version")}
                min="1"
                error={errors.version?.message}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Status
              </label>
              <select
                {...register("status")}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="draft">Draft</option>
                <option value="active">Active</option>
                <option value="archived">Archived</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Organization *
              </label>
              <select
                {...register("organization_id")}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">Select organization</option>
                {organizations?.map((org) => (
                  <option key={org.id} value={org.id}>
                    {org.name}
                  </option>
                ))}
              </select>
              {errors.organization_id && (
                <p className="text-red-600 text-sm mt-1">
                  {errors.organization_id.message}
                </p>
              )}
            </div>
          </div>

          {/* Questions Section */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-900">Questions</h3>
              <Button
                type="button"
                onClick={addQuestion}
                leftIcon={<Plus className="w-4 h-4" />}
                size="sm"
              >
                Add Question
              </Button>
            </div>

            <div className="space-y-4">
              {questionFields.map((question, questionIndex) => (
                <Card key={question.id} className="border border-gray-200">
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <h4 className="font-medium">
                        Question {questionIndex + 1}
                      </h4>
                      <div className="flex items-center space-x-2">
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => toggleQuestionExpansion(questionIndex)}
                        >
                          {expandedQuestions.has(questionIndex) ? (
                            <ChevronUp className="w-4 h-4" />
                          ) : (
                            <ChevronDown className="w-4 h-4" />
                          )}
                        </Button>
                        {questionFields.length > 1 && (
                          <Button
                            type="button"
                            variant="outline"
                            size="sm"
                            onClick={() => removeQuestion(questionIndex)}
                            leftIcon={<Trash2 className="w-4 h-4" />}
                          >
                            Remove
                          </Button>
                        )}
                      </div>
                    </div>
                  </CardHeader>

                  {expandedQuestions.has(questionIndex) && (
                    <CardContent className="space-y-4">
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">
                            Order
                          </label>
                          <Input
                            type="number"
                            {...register(
                              `questions.${questionIndex}.question_order`,
                            )}
                            min="1"
                            error={
                              errors.questions?.[questionIndex]?.question_order
                                ?.message
                            }
                          />
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">
                            Type
                          </label>
                          <select
                            {...register(`questions.${questionIndex}.type`)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                          >
                            <option value="single_choice">Single Choice</option>
                            <option value="multiple_choice">
                              Multiple Choice
                            </option>
                            <option value="text">Text Answer</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">
                            Points
                          </label>
                          <Input
                            type="number"
                            step="0.1"
                            {...register(`questions.${questionIndex}.points`)}
                            min="0"
                            error={
                              errors.questions?.[questionIndex]?.points?.message
                            }
                          />
                        </div>
                      </div>

                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">
                          Question Prompt *
                        </label>
                        <textarea
                          {...register(`questions.${questionIndex}.prompt`)}
                          placeholder="Enter the question..."
                          rows={3}
                          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                        />
                        {errors.questions?.[questionIndex]?.prompt && (
                          <p className="text-red-600 text-sm mt-1">
                            {errors.questions[questionIndex]?.prompt?.message}
                          </p>
                        )}
                      </div>

                      {/* Choices for single/multiple choice questions */}
                      {watch(`questions.${questionIndex}.type`) !== "text" && (
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-2">
                            Answer Choices
                          </label>
                          <div className="space-y-2">
                            {["A", "B", "C", "D"].map((label, choiceIndex) => (
                              <div
                                key={choiceIndex}
                                className="flex items-center space-x-3"
                              >
                                <div className="flex items-center space-x-2">
                                  <input
                                    type="checkbox"
                                    {...register(
                                      `questions.${questionIndex}.choices.${choiceIndex}.is_correct`,
                                    )}
                                    className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                                  />
                                  <span className="text-sm font-medium w-6">
                                    {label}.
                                  </span>
                                </div>
                                <Input
                                  {...register(
                                    `questions.${questionIndex}.choices.${choiceIndex}.choice_text`,
                                  )}
                                  placeholder={`Choice ${label}`}
                                  className="flex-1"
                                />
                                <input
                                  type="hidden"
                                  {...register(
                                    `questions.${questionIndex}.choices.${choiceIndex}.choice_label`,
                                  )}
                                  value={label}
                                />
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  )}
                </Card>
              ))}
            </div>

            {errors.questions && (
              <p className="text-red-600 text-sm mt-2">
                {errors.questions.message}
              </p>
            )}
          </div>

          <div className="flex justify-end space-x-3 pt-4 border-t">
            <Button type="button" variant="outline" onClick={onCancel}>
              Cancel
            </Button>
            <Button type="submit" disabled={createTestMutation.isPending}>
              {createTestMutation.isPending ? "Creating..." : "Create Test"}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
