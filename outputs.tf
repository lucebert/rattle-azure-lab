output "public_ip" {
  description = "Public IP address of the VM."
  value       = azurerm_public_ip.this.ip_address
}

output "ssh_command" {
  description = "SSH command to connect to the VM."
  value       = "ssh ${var.admin_username}@${azurerm_public_ip.this.ip_address}"
}

output "resource_group" {
  description = "Resource group (delete it to remove everything)."
  value       = azurerm_resource_group.this.name
}

output "game_url" {
  description = "Web terminal URL for the cookbook games (after running scripts/serve-game.sh on the VM)."
  value       = "http://${azurerm_public_ip.this.ip_address}:${var.web_port}"
}
