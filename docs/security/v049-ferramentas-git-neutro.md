---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ferramentas-git-neutro
commit: b556c12c5479afd05310fe377468e179bb56061d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v049 (E1.3973), ferramentas de teste pelo caminho protegido do git (PR 1737), revalidação

Delta lido: de 0ac491db a b556c12c, isto é, a junção com a develop (90e20011), os ajustes da spec e do teste do mapa (475ba4c9, 1f0e0f46) e a retirada de `--submodule=short` (b556c12c), com o `git()` de `bin/forge-check` que a sustenta. A rodada anterior, sobre 0ac491db, aprovou sem achado.

Gatilhos: controles do Forge (ferramentas de teste e de mutação que o portão usa)

**afrouxamento real: não.** A opção saiu da chamada porque o caminho protegido já a impõe em toda leitura; o resultado é o mesmo. Segue declarado no PR o que já estava na rodada anterior: mudança não commitada dentro de um submódulo vira aviso, e a troca de commit dele continua contando.

- ci: b556c12c5479afd05310fe377468e179bb56061d verde

## Detalhe dos achados
Sem achado neste delta.

**O submódulo segue fechado nos dois pontos?** Sim. `bin/forge_apoio_testes.py:150` e `bin/forge_erros.py:312` leem pelo `git()` do `forge-check`, que leva `diff.submodule=short` na linha de comando (`bin/forge-check:650`), acima da configuração. Em repositório descartável, com a configuração contrária vinda de cinco origens (cópia, usuário, worktree e duas formas de ambiente) e dois valores, nenhuma leitura entrou no submódulo, e a troca de commit dele seguiu à vista. Controle: sem a opção no `git()`, a mesma sonda acusa os dois pontos.

**Algum teste que prova isso saiu?** Não. `Submodulo.test_diff_entre_commits_nao_entra_no_submodulo` exercita os dois pontos e está igual. Saíram só dois mutantes, que tiravam a opção repetida e já não mudavam o resultado. A guarda única tem mutante próprio em `tests/mutantes/v049-git-neutro-gancho-da-config-4.json`, provado pelos testes `DiffEntreCommits`.

**A junção tirou proteção de alguma leitura?** Não. O conflito foi só nas listas de testes do `bin/forge-testes`, e as entradas dos dois lados ficaram. Nos cinco arquivos de `bin/`, o diff do PR contra a develop é o mesmo de antes, fora a opção retirada, e a develop não trouxe a eles chamada nova de git.

**Ajustes de teste:** a isenção acompanha a mesma linha de código, que mudou de número; o teste do mapa passou a levar o `forge-check`, de que a ferramenta precisa.

**Conferido aqui:** 43 testes verdes (`test_ferramentas_git_neutro`, `test_mapa_calculado` e `test_git_neutro.DiffEntreCommits`). A mutação do diff está verde no CI, run 51820051793.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura, testes do delta e sonda local em repositório descartável, com git 2.53. A suíte inteira e a mutação ficam no CI.
