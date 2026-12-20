variable "subscription_id" {
  description = "Azure subscription ID (az account show --query id -o tsv)."
  type        = string
}

variable "prefix" {
  description = "Prefix for resource names."
  type        = string
  default     = "rattle-lab"
}

variable "location" {
  description = "Azure region."
  type        = string
  default     = "francecentral"
}

variable "vm_size" {
  description = "VM size. Must be x86-64 with AVX2 and at least 32 GiB of RAM for the bootstrap. D16s_v5 = 16 vCPU / 64 GiB (Intel, AVX2 + AVX-512)."
  type        = string
  default     = "Standard_D16s_v5"
}

variable "os_disk_size_gb" {
  description = "OS disk size in GB (Rattle + Bazel and Rust caches)."
  type        = number
  default     = 128
}

variable "admin_username" {
  description = "Linux admin username."
  type        = string
  default     = "azureuser"
}

variable "ssh_public_key_path" {
  description = "Path to the SSH public key."
  type        = string
  default     = "~/.ssh/id_ed25519.pub"
}

variable "allowed_ssh_cidr" {
  description = "CIDR allowed to connect over SSH, e.g. \"203.0.113.10/32\" (curl -s ifconfig.me)."
  type        = string

  validation {
    condition     = can(cidrhost(var.allowed_ssh_cidr, 0)) && var.allowed_ssh_cidr != "0.0.0.0/0"
    error_message = "Provide a valid, restricted CIDR (not 0.0.0.0/0)."
  }
}

variable "web_port" {
  description = "Port of the web terminal (ttyd) that serves the cookbook games, open to allowed_ssh_cidr only."
  type        = number
  default     = 7681
}

variable "dns_label" {
  description = "DNS label of the public IP: the VM is reached as <label>.<location>.cloudapp.azure.com. Null for none."
  type        = string
  default     = null
}

variable "public_web" {
  description = "Open HTTP and HTTPS to everyone, to publish a game through Caddy (scripts/serve-https.sh)."
  type        = bool
  default     = false
}

variable "rattle_repo_url" {
  description = "Rattle repository to clone."
  type        = string
  default     = "https://github.com/anthropics/rattle.git"
}

variable "auto_bootstrap" {
  description = "Run ./bootstrap.sh automatically (in tmux) on first boot. Takes 4 to 6 hours."
  type        = bool
  default     = false
}

variable "auto_shutdown_time" {
  description = "Daily auto-shutdown time (HHMM), null to disable."
  type        = string
  default     = "2300"
}

variable "auto_shutdown_timezone" {
  description = "Windows time zone for the auto-shutdown schedule."
  type        = string
  default     = "Romance Standard Time"
}

variable "tags" {
  description = "Tags applied to all resources."
  type        = map(string)
  default = {
    project = "rattle-azure-lab"
  }
}
