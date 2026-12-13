variable "namespace" {
  description = "Kubernetes namespace for Fraud Detection MLOps"
  type        = string
  default     = "fraud-detection"
}

variable "app_replicas" {
  description = "Number of API pod replicas"
  type        = number
  default     = 3
}

variable "image_name" {
  description = "Docker image for the FastAPI fraud prediction service"
  type        = string
  default     = "fraud-detection-api:v1"
}
