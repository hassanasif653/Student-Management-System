terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "app_network" {
  name = "student_mgmt_net"
}

resource "docker_volume" "app_data" {
  name = "student_mgmt_data"
}

resource "null_resource" "deployment_info" {
  triggers = {
    app_name = "student-management-system"
    env      = "development"
  }
}