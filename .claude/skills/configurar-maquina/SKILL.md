---
name: configurar-maquina
description: Configura este computador (Linux, macOS ou Windows, e o WSL de cada um) para usar o Second Brain com o Claude Code — bloco do vault em ~/.claude/CLAUDE.md, leitura do vault e regra contra git push em ~/.claude/settings.json, marketplace local 99 System/Plugins com os plugins dev e brain, plugins registrados em plugins.txt e o link legado do load-brain. Use quando o usuário pedir para configurar a máquina, instalar ou reinstalar o brain, ou depois de clonar ou mover o vault. Só opera em sessão iniciada na raiz do vault.
---

# Configurar máquina

`99 System/AI/setup.md` é o protocolo oficial. Esta skill resume a ordem de execução; em caso de divergência, siga o protocolo.

1. Confirme que a sessão foi iniciada na raiz do vault (AGENTS.md e `99 System/AI/` no diretório principal). Caso contrário, pare e explique que a configuração exige uma sessão iniciada no vault.
2. Leia `99 System/AI/setup.md`.
3. Identifique o sistema operacional, o caminho absoluto do vault e o diretório de configuração do Claude Code.
4. Faça a detecção e mostre ao usuário o que falta ou aponta para outro caminho. Se a skill foi acionada por pedido direto, siga; se foi uma proposta sua, confirme antes.
5. Execute os passos do protocolo em cada ambiente (Windows e WSL): bloco do `CLAUDE.md`, mescla do `settings.json` (validando o JSON e removendo os hooks antigos), marketplace e plugins `dev` e `brain`, plugins de `99 System/Plugins/plugins.txt`, links do formato antigo e verificação.
6. Relate o que mudou, quais plugins foram instalados ou falharam e o que fica com o usuário.
