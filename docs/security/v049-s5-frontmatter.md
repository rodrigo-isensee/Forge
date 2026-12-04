---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-s5-frontmatter
commit: 9bd89ae7bc7c31919c942872dd0d8240ecb03315
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (E1.47, PR 1157, S5-FRONTMATTER-TRACOS)

Classe T, em paralelo ao review (E1.9) e ao QA (E1.10) no mesmo head. Escopo lido: diff `88c4886e..9bd89ae7`, só `tests/test_decisor.py` (+21, classe `Frontmatter`), `tests/test_forge_pareceres.py` (+12, classe `Frontmatter`) e `changelog.d/v049-s5-frontmatter.md` (+2). Nenhum arquivo de `bin/`, hook, workflow ou configuração muda.

## Gatilhos
Gatilhos: nenhum (só testes de guarda; os leitores de frontmatter em `bin/forge_decisor.py` e `bin/forge_pareceres.py` não mudam).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Os testes são puros (chamam `frontmatter` com texto literal, sem subprocesso, rede, arquivo nem variável de ambiente); o `sys.path.insert` em `tests/test_decisor.py` é desfeito no `finally` e aponta só para o `bin/` do próprio repositório. Os casos novos reforçam a guarda do leitor que a catraca de pareceres usa: um valor com `---` não fecha o cabeçalho cedo, o que impediria forjar campos (ex.: `parecer:`) pelo corpo de um valor. O fragmento de changelog não traz segredo nem termo de projeto.

## Verificação
- Testes novos: `python3 -m unittest tests.test_decisor.Frontmatter tests.test_forge_pareceres.Frontmatter`, `Ran 4 tests ... OK`.
- Suíte inteira: só no CI (`gh pr checks 1157`, run 47231173706), todos os checks do head verdes, salvo `bateria (espera parecer)`, que aguarda este parecer.
- ci: 9bd89ae7bc7c31919c942872dd0d8240ecb03315 verde
- Mutante: não rodou; carga 9.43 em `/proc/loadavg`, acima do limite 8 do brief, e o item não tem spec declarada. A sonda de mutante manual do review (E1.9) cobre o defeito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e os testes da biblioteca padrão. `gitleaks` não está no PATH (lacuna registrada); o diff de 35 linhas foi lido à mão, sem segredo.
