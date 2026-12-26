---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: dc15652d391ee5324bc8753b4dce6620fc775551
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, E900.357 (PR 1788)

Reprovado por um motivo só: a suíte do commit revisado está vermelha por causa deste PR (A1). Na segurança, a mudança está correta: o prazo do git estourado ao resolver a base ou o head troca o código de saída 1 pelo 2, com uma linha de motivo, e nenhum caminho novo termina em 0.

Gatilhos: CI/CD (o passo de mutação lê o código de saída de `bin/forge-mutante`).

CI do commit revisado: vermelho na suíte, parte 1/10; as outras nove partes, a mutação da spec, a instalação e a catraca estão verdes.

## Achados
- A1 (bloqueante) tests/test_testes_tocados.py:713 · reproduzido: a lista fixa dos módulos que o mapa dá para `bin/forge-mutante` não tem `test_prazo_do_git_sem_veredito`, que o PR criou e o mapa já inclui; a suíte falha. Correção: incluir o módulo na lista esperada.

## Sondas
- S1 · tests.test_testes_tocados.MapaCobreOQueOsTestesLeem.test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa · espera: OK · obtido: FAILED (failures=1), sobra `test_prazo_do_git_sem_veredito` no plano

## Respostas às perguntas
1. **O prazo estourado pode virar verde?** Não. As duas ferramentas saem 2 antes de rodar qualquer teste ou mutante (`bin/forge-testes:1336-1340`, `bin/forge-mutante:2059-2061` e, com `--base`, `bin/forge-mutante:1835-1837`).
2. **E no CI, que lê o código de saída?** Também não. O passo da mutação usa `pipefail` e devolve o código da ferramenta (`.github/workflows/ci.yml:878-879`), e o agregador só aceita `success`. O diário marca como ruim todo código diferente de 0 (`.github/workflows/diario.yml`). O placar da release, que é medida e não portão, conta a spec em `falhas=`, e não como recusada.
3. **Pode virar "sem prova"?** Não. "Nada alterado; sem prova" continua a sair 1 e só depois de a base e o head serem resolvidos. O prazo diz "sem veredito", no stderr.
4. **Alguma guarda da mutação ou do vermelho fica mais fraca?** Não. Só o prazo muda de tratamento: outro erro do git sobe como na develop, a referência que não resolve segue recusada com 2 e a mesma mensagem, e o limite de tempo do git é o mesmo. A classificação dos testes e dos mutantes não está no diff.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Em relação à develop, nenhuma recusa saiu, nenhum código de falha virou 0, e nenhum teste, asserção ou check foi retirado. A correção do A1 acrescenta um módulo à lista esperada e também não afrouxa.

## Provas
- Prazo real, em repositório de brinquedo, com um git que não responde ao resolver a referência e o comando no formato do passo do CI: `forge-mutante` (head e base) e `forge-testes --vermelho` (base e head) saem 2, com a linha do motivo. `--conferir` e `--cobertura`, fora do diff, também saem 2.
- O registro dessa rodada, lido pelo anotador do CI, sai como erro com o motivo; lido pelo placar, não conta mutante morto nem recusa.
- `tests.test_prazo_do_git_sem_veredito`: 8 testes, `OK`, na cópia de revisão. O módulo carrega pelo nome e pela descoberta da suíte; a falha de carga da rodada anterior sumiu.
- A1: a mesma falha no CI e na cópia de revisão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e de quem lê o código de saída, a sonda do prazo e os testes do diff. Suíte e mutação só no CI.
