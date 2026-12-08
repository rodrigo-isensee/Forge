---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-limpeza-jarvis-forge
commit: 119ed2be131ec4fb6765901cc8aafe29d9a1e8d0
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1329, LIMPEZA-CLONES-VELHOS, PR-9)

Etapa E1.1008. Escopo: o delta de `scripts/jarvis-forge`, `bin/forge-testes` (duas linhas do MAPA), `tests/test_jarvis_forge_limpeza.py` e as duas specs de mutante, contra o desenho `docs/arquitetura/limpeza-clones-velhos.md` (opção A, casos de abuso A1 a A11) e o `bin/forge-copia varrer --apagar` já revisado nas PRs 3 e 4 (`docs/security/v049-copia-varrer-apagar.md`, `docs/security/v049-copia-varrer-fd.md`).

Gatilhos: remoção de pasta fora do sandbox, execução de ferramenta da fábrica fora do sandbox ao fechar a sessão.

## Resumo
O gatilho está bem posto: a ferramenta é sempre a da cópia vigente (escrita negada ao sandbox), nunca a do `~/Forge` (teste `test_vigente_sem_varrer_avisa_e_limpar_sai_1_sem_usar_o_forge`); `FORGE_LIMPEZA` e `FORGE_LIMPEZA_TETO` são validados antes de abrir (rc 2); `--limpar` recusa `--dev` e `--atualizar-vigente`; o rc do claude é preservado; o registro fica em `${XDG_STATE_HOME}/forge`, fora do alcance dos agentes; dentro do tmux a limpeza roda uma vez. Os 11 testes do módulo passam localmente. Falta um requisito de segurança do desenho (A1 abaixo), e o CI do head não está verde.

## Achados
- A1 (bloqueante) scripts/jarvis-forge:126 · A ferramenta roda pelo shebang (`env python3`), sem `-I`, fora do sandbox: descumpre o desenho ("O comando é python3 -I") e o AR-5. Correção: `timeout "$teto_limpeza" python3 -I "$ferramenta" varrer --apagar` e um teste que confere o `-I` no argv.

## Sondas

## Detalhe dos achados
**A1.** Evidência: `scripts/jarvis-forge:126` chama `"$ferramenta" varrer --apagar`; `bin/forge-copia:1` é `#!/usr/bin/env python3`. O mesmo script já usa `python3 -I` nos outros pontos que decidem (`scripts/jarvis-forge:102` e `:258`). Caminho: a limpeza roda no shell do dono, sem sandbox, e apaga pastas; sem `-I`, o interpretador honra `PYTHONPATH`, `PYTHONHOME` e o site do usuário, de modo que qualquer módulo injetado por esses caminhos executa com o poder de apagar fora do sandbox. Hoje não achei caminho de escrita do sandbox até esses pontos, por isso a severidade é baixa; o bloqueio vem do requisito explícito do desenho, não de exploração provada. Conferido que a troca é compatível: `python3 -I bin/forge-copia --help` sai 0 (o `forge-copia` põe a própria pasta no `sys.path`, `bin/forge-copia:77`). Esforço P. Dono: `tech-lead`. Teste: o `forge-copia` falso do `tests/test_jarvis_forge_limpeza.py` grava o argv; o teste confere que a chamada passa por `python3 -I`, com mutante que tira o `-I`.

**Cartão fora do delta (G1.2, não bloqueia este PR).** `bin/forge-copia:599` (`terminar_lixo`) apaga tudo do `.lixo/` sem conferir de novo; uma varredura cortada entre o rename (`bin/forge-copia:696`) e a conferência seguinte (`bin/forge-copia:701`, que pode ir à rede) deixa no `.lixo/` uma cópia que a próxima varredura apaga sem a terceira `sujeira()` (A5 e A9 do desenho). O teto desta PR torna o corte rotineiro (toda saída que passa de `FORGE_LIMPEZA_TETO`). Correção mínima proposta: o rename para `.lixo/` só vale como "aprovado para apagar" depois da conferência, por exemplo conferindo no `.lixo/` com nome `pendente-*` e renomeando para o nome final só depois; o `terminar_lixo` devolve `pendente-*` ao nome original em vez de apagar. Dono: `tech-lead`. Severidade: baixa (exige escrita na cópia na janela entre a 2ª conferência e o rename, já protegida por agente vigente e recência de 60 min).

**Conflito do MAPA (`bin/forge-testes:232` e `:258`):** é de review (`tech-lead`), não de segurança; as duas linhas só acrescentam o módulo novo às tuplas e não afrouxam nenhuma cobertura.

**CI:** no head 119ed2be, `gh pr checks 1329` mostra `bateria (pareceres)` vermelho e `bateria (passos)`, `instalação (python 3.14)` e `catraca (conferência)` pendentes; este parecer não aprovaria sem o CI todo verde, mesmo sem A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do delta e do `forge-copia` da branch; `tests/test_jarvis_forge_limpeza.py` rodado sozinho (11 testes, OK), com `FORGE_SUITE_PROCS=1`. A suíte inteira fica no CI.
