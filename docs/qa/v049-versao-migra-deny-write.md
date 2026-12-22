---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-migra-deny-write
commit: 497a38908b3f9278c38c54509acdc62c36aef0b2
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049, E1.3352 (PR 1657, migração 0.50.5, volta 1)

Migração que acrescenta `.forge/run/versao-nova` e `.forge/run/abertura` ao `denyWrite` de projeto com sandbox ligado. Revalidação: o delta desde `fc9fe2787` no domínio do QA são três frases em `migrations/0.50.5/LEIA.md`. O resto do parecer da primeira rodada segue valendo; as seções de execução abaixo, salvo a da volta 1, são daquele head.

- ci: 497a38908b3f9278c38c54509acdc62c36aef0b2 verde

No `gh pr checks 1657`, lido com o head do PR em `497a38908`, tudo passou fora `bateria (espera parecer)`, pendente pelos pareceres; os jobs de push na `develop` e a cobertura informativa saem como pulados.

## Volta 1: o A2 da segurança fechou

| Frase nova do LEIA | Conferência no código | Resultado |
|---|---|---|
| Sandbox ligado só no `settings.local.json` | `migrations/0.50.5/migrar` só abre o `settings.json`; sonda: saiu 0 com "sem mudança em .claude/settings.json" e o `settings.local.json` ficou igual | confere |
| Sem `allowUnsandboxedCommands` igual a `false` | a migração não lê nem grava a chave; o Forge a impõe como `false` no modelo e no `--ligar-sandbox` (`bin/forge-upgrade`, `IMPOSTOS_DO_SANDBOX`). O efeito da chave é do Claude Code e não foi medido aqui | confere com o código do Forge |
| Apagar a `forge/upgrade-0.50.5` antes de repetir | `bin/forge-upgrade`, `branch_ja_existe`, com o nome vindo da versão-alvo; sonda: repetir sai 2, na branch criada e na `develop`; depois de `git branch -d` e de trocar o atalho por pasta, sai 0 com as duas entradas | confere |

Quando a parada é no primeiro passo, a recusa diz que a branch "já foi mesclada" (ela não tem commit próprio) e sugere o mesmo `git branch -d`; a orientação do LEIA vale. Os três itens do A2 estão ditos.

- Testes do módulo (`python3 -m unittest tests.test_migracao_0_50_5`): `Ran 13 tests`, `OK`.
- Mutantes (as 4 specs, `--base fc9fe278799770690ba50b62411d177604b2e68a`): `nenhum mutante da spec cai no diff da --base; nada foi executado` · `base=fc9fe278799770690ba50b62411d177604b2e68a mb=fc9fe278799770690ba50b62411d177604b2e68a rev=497a38908b3f9278c38c54509acdc62c36aef0b2`. Os jobs de mutação das 4 specs passaram no CI deste head.
- Nenhum teste novo: não há vermelho a repetir.

## Achados

- A1 (recomendado) bin/forge-upgrade:192 · com rc 0 o stdout da migração é descartado: em settings com chave repetida ou BOM o "aviso ... à mão" não aparece, a versão 0.50.5 é gravada e a migração não volta; o projeto segue sem as duas entradas, sem saber. Cartão: UPGRADE-MOSTRA-SAIDA-DA-MIGRACAO.

## Severidade do achado

O A1 é médio e não bloqueia: o script cumpre o requisito (avisa, sai 0, não altera), o descarte está em `bin/forge-upgrade`, que o PR não toca e o brief da implementação excluiu, e o projeto afetado não fica pior do que estava. A frase "fica intacto, com um aviso" do `migrations/0.50.5/LEIA.md` só vale rodando o `migrar` direto.

## Critério → teste → resultado
| Critério (E1.3314 e E1.3336) | Teste (`tests/test_migracao_0_50_5.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| Ataque (a), atalho simbólico | `test_a_settings_como_atalho...`, `test_a_pasta_claude_como_atalho...` | alvo fora do projeto, alvo inexistente | passou |
| Ataque (b), `allowUnsandboxedCommands` ligado | caso `allow-unsandboxed-true` | acrescenta mesmo assim | passou |
| Ataque (c), apagar ou reordenar entrada | casos `deny-write-do-projeto-na-ordem`, `repetida-do-projeto-fica` (texto inteiro) | ordem, repetidas | passou |
| Ataque (d), escrita pela metade | `test_d_gravacao_que_falha...`, `test_d_troca_o_arquivo_inteiro...` | falha no `replace` e no `fchmod`, inode | passou |
| Ataque (e), `enabled` só parecido com verdadeiro | casos `enabled-numero-1`, `-texto-true`, `-texto-sim`, `-nulo`, `-falso`, `-ausente` | booleano exato | passou |
| Ataque (f), caminho parecido | caso `caminho-parecido-nao-conta` | `.bak`, `./`, barra final | passou |
| Rodar duas vezes não muda o arquivo | `test_casos_antes_e_depois_e_rodar_de_novo_nao_muda` (bytes e inode) | todos os casos | passou |
| Ilegível ou tipo errado não altera | `test_ilegivel_ou_com_tipo_errado...`, `test_settings_que_nao_e_arquivo_comum...` | vazio, FIFO, aninhamento fundo | passou |
| Ausente não cria nada | `test_sem_settings_ou_sem_a_pasta...`, `test_nao_cria_os_arquivos_de_controle` | sem pasta | passou |
| `LEIA.md`, "requer migração" e passo da pessoa | `test_leia_resume_para_o_forge_upgrade...` | n/a | passou |

Sobre (b): a migração não precisa avisar quando `allowUnsandboxedCommands` não é `false`. A exigência das três condições é do PR-1e1, e hoje o aviso se perderia pelo A1. O julgamento de segurança é do parecer de segurança.

Acessibilidade e E2E de tela: não se aplicam (sem interface).

## Cenários e resultado real

**Testes do diff** (`python3 -m unittest tests.test_migracao_0_50_5 tests.test_sandbox_controle`): `Ran 29 tests`, `OK (skipped=2)`. Os 2 pulados são de `tests.test_sandbox_controle.SandboxNegaEscrita` (o bwrap não monta aqui) e contam como não rodados neste local; o PR não os muda.

**Vermelho** (`bin/forge-testes --vermelho fcc789a27bb39eba0d7926065e592dc03118faa0 --modulos test_migracao_0_50_5`):
```
vermelho: base=fcc789a27bb3 head=fc9fe2787997 módulos=test_migracao_0_50_5 (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-versao-migra-deny-write.md, migrations/0.50.5/LEIA.md, migrations/0.50.5/migrar
contagem: prova (API ausente)=3; prova (asserção)=9; prova (exceção)=1
```
Os 13 testes do módulo passam no head e nenhum passa na base.

**Mutantes** (as 4 specs `tests/mutantes/v049-versao-migra-deny-write*.json` numa rodada, `rev=fc9fe2787997`): os 26 morreram, nenhum sobrevivente nem sem veredito. Dois morreram por erro do teste com o controle verde (guardas em `migrations/0.50.5/migrar:31` e `:82`). O semáforo da máquina saiu 3 no sandbox e a rodada seguiu sem a vez, com a máquina ociosa.

**Cobertura de mutantes** (`bin/forge-mutante --cobertura --base fcc789a27bb39eba0d7926065e592dc03118faa0`): as linhas listadas de `migrations/0.50.5/migrar` saíram como `coberta`.

**Ponta a ponta** (`bin/forge-upgrade --ate 0.50.5` em projetos descartáveis com `.forge/versao` 0.50.4):

| Settings | rc | Entradas depois | `migrar` duas vezes a mais |
|---|---|---|---|
| o do modelo | 0 | presentes, commit "migração 0.50.5" | "sem mudança", arquivo igual |
| chave repetida | 0 | ausentes, sem aviso na saída, versão 0.50.5 gravada (A1) | aviso, arquivo igual |
| com BOM | 0 | ausentes, sem aviso da migração, versão 0.50.5 gravada (A1) | aviso, arquivo igual |

**Versão e base:** a última tag é `v0.50.4`, então 0.50.5 ainda não foi publicada. `git merge-tree --write-tree origin/develop HEAD` (develop em `fe7ebbc06`) saiu sem conflito.
