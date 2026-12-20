# rattle-azure-lab

Terraform infrastructure as code that creates an Azure Linux x86-64 VM able to build and test
[Rattle](https://github.com/anthropics/rattle), Anthropic's verified programming language (research preview).

## Why a VM?

Rattle only targets **x86-64 Linux with AVX2**. Bootstrapping its toolchain needs
**32 GiB of RAM**, about 10 GB of disk, and **4 to 6 hours on 12 cores**. This project creates a machine that fits.

## What gets created

| Resource | Details |
|---|---|
| Resource group | `rattle-lab-rg` |
| VM | `Standard_D16s_v5` (16 vCPU, 64 GiB, Intel AVX2/AVX-512), Ubuntu 24.04 |
| Disk | 128 GB Premium SSD |
| Network | VNet, static public IP, NSG allowing SSH from your IP only |
| Auto-shutdown | Every day at 23:00 (Paris time) to keep costs down |

On first boot, cloud-init installs `gcc`, `git`, `tmux`, Rust (rustup) and Bazelisk (as `bazel`),
and clones the Rattle repository into `~/rattle`.

## Prerequisites

- [Terraform](https://developer.hashicorp.com/terraform/install) >= 1.6
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), signed in with `az login`
- An SSH key at `~/.ssh/id_ed25519.pub`
- A quota of at least 16 DSv5-family vCPUs in the chosen region

## Usage

```bash
cp terraform.tfvars.example terraform.tfvars   # then set subscription_id and allowed_ssh_cidr
terraform init
terraform plan
terraform apply
```

Then:

```bash
ssh azureuser@$(terraform output -raw public_ip)
ls ~/CLOUD_INIT_DONE                         # wait until this file exists (a few minutes)
tmux new -s bootstrap ~/bootstrap-rattle.sh  # 4 to 6 hours; detach: Ctrl-b d; reattach: tmux attach -t bootstrap
```

With `auto_bootstrap = true`, the build starts by itself on first boot: `tmux attach -t bootstrap`.

> ⚠️ The 23:00 auto-shutdown also stops a running bootstrap. Start it early, or set `auto_shutdown_time = null`.

## Playing the cookbook games in a browser

`scripts/serve-game.sh` serves a game with [ttyd](https://github.com/tsl0922/ttyd) as a systemd service.
The port (`web_port`, 7681 by default) is open to `allowed_ssh_cidr` only.

```bash
scp scripts/serve-game.sh azureuser@$(terraform output -raw public_ip):~/
ssh azureuser@$(terraform output -raw public_ip) '~/serve-game.sh ~/01-yokai-night'
open "$(terraform output -raw game_url)"
```

### Publishing a game for testers

To share a game with anyone, give the VM a DNS name and open HTTPS to the world in
`terraform.tfvars`, then put [Caddy](https://caddyserver.com) in front of ttyd. Caddy gets a
Let's Encrypt certificate by itself, redirects HTTP to HTTPS and passes the websocket through;
ttyd's own port stays closed to everyone but `allowed_ssh_cidr`.

```hcl
dns_label  = "akari"   # akari.<location>.cloudapp.azure.com
public_web = true      # ports 80 and 443 open to the Internet
```

```bash
terraform apply
scp scripts/serve-https.sh azureuser@$(terraform output -raw public_ip):~/
ssh azureuser@$(terraform output -raw public_ip) "~/serve-https.sh $(terraform output -raw fqdn)"
open "$(terraform output -raw public_game_url)"
```

Each visitor gets a game of their own (ttyd starts one per connection, up to `--max-clients`).
The game is down while the VM is stopped, so for testers set `auto_shutdown_time = null` or
tell them the hours.

## Testing Rattle

Once `~/rattle/rattle/build/rattle` is built, from `~/rattle/rattle`:

```bash
echo hello | bazel run //tests/programs/cat    # proves a program that copies its input, then runs it
bazel test //tests/runner/stack:stack_test     # runs a crate's #[test] functions
```

See the [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md).

## Cookbook

Visual programs written in Rattle and run on this VM: see [`cookbook/`](cookbook/).

| Recipe | What it shows |
|---|---|
| [01 - Yokai Night](cookbook/01-yokai-night/) | A real-time ASCII game with dynamic lighting, in Rattle's Rust dialect |

## Costs and cleanup

A `Standard_D16s_v5` costs a few euros per hour while running (check the
[Azure pricing calculator](https://azure.microsoft.com/pricing/calculator/)). The disk is billed even when the VM is stopped.

```bash
az vm deallocate -g rattle-lab-rg -n rattle-lab-vm   # stop the VM (the disk stays)
terraform destroy                                    # delete everything
```

## Disclaimer

Rattle is an unaudited, unmaintained research preview. Do not use it in production.
This project is not affiliated with Anthropic.

## License

MIT
