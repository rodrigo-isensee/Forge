---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-instala-pelo-modelo
commit: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-brief-copia-instala-pelo-modelo (E1.4006, PR 1822)

Pode entrar. O brief passa a mandar `--instalar` na cópia nova, e na de revisão isso roda código de uma branch ainda não revisada. O risco é o mesmo de hoje: o revisor já roda os testes dela, no mesmo sandbox e com o mesmo usuário.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-check`, em `PROTEGIDOS` de `tests/catraca.py:48-49`).

## Achados
- A1 (recomendado) bin/forge-copia:2146 · não explorável: o sandbox dos agentes é obrigatório e não exclui o forge-copia. `--revisao --instalar` fora dele instalaria a branch não revisada na máquina do dono. Guarda no corte K3 (E1.4000): sem SANDBOX_RUNTIME, não instala, avisa e sai 0.

## Sondas

## Detalhe dos achados
**Conclusão da E1.3998 confirmada no código** (seção 4 de `v049-copia-tmp-pack-e-espera.md`, na pasta de controle):
- **Roda código da branch:** com `--revisao`, o clone vai ao head remoto da branch e chama `instalar` em seguida (`bin/forge-copia:2146`), antes de o revisor ler o diff. Os comandos são fixos e vêm da versão instalada do Forge, não da branch (`stacks()`), mas rodam na pasta da branch (`:703`) e leem a configuração e o projeto dela. Um deles instala o próprio projeto e executa o build dele. Outro não traz a opção de ignorar scripts, e o que a traz ainda obedece à configuração da branch (sonda S19 da E1.3998, que não repeti).
- **O que segura:** o sandbox, obrigatório no Forge (`.claude/settings.json:3-5`) e no modelo de projeto (`templates/projeto/.claude/settings.json:27-29`); nenhum dos dois exclui o `forge-copia`. As variáveis de credencial saem do ambiente (`bin/forge-copia:332`). Ignorar scripts não é barreira.
- **O que muda:** só o momento, agora antes da leitura do diff. No próprio Forge nada é instalado, porque não há lockfile detectado (`tests/test_brief_copia_instala.py`).

**A1** · severidade baixa · caminho: alguém roda à mão, fora do sandbox, o comando copiado do brief, e a branch executa código com o usuário do dono · esforço P · dono: o agente da E1.4000. **Entra no K3, não aqui:** a correção é na função `instalar` ou na chamada dela, em `bin/forge-copia`, que este PR não toca e que o K3 já altera. Teste: sem a variável, o comando falso de instalação não é chamado e o rc é 0; com ela, é chamado. Não segura este PR.

**Afrouxa regra? Não.** O diff de `bin/forge-check` (`:12433`, `:12552-12557`) só troca o texto de duas linhas do brief. Nenhuma conferência, bloqueio ou código de saída muda. As três asserções de `tests/test_forge_copia.py` acompanham o texto e seguem exatas. A catraca pede o rótulo porque o arquivo é protegido; quem o aplica é o dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. A espera adulterada segue no aceite da D2 (14/12) e não muda aqui: a criação automática continua desligada (`ESPERA_AUTOMATICA`).

- ci: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295 verde

No CI do head revisado, só `bateria (espera parecer)` e `catraca (espera rótulo)` estavam pendentes. Rodei 30 testes locais, todos verdes: `tests.test_brief_copia_instala` e as duas classes do brief em `tests.test_forge_copia`. O resto foi leitura estática. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
