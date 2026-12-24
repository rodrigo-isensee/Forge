---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-resto
commit: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3802), lista de guarda igual à da catraca (PR 1714)

Escopo lido: o diff de 8cf4145d a d2423f9f (`bin/forge-changelog`, ADR 0021 item 3, `tests/test_changelog_guarda.py`, as specs de mutante e o fragmento), mais `PROTEGIDOS`, `VIGIADOS_DO_ROTULO` e `FORMA_COMPILADA` da catraca e o job `release` de `.github/workflows/release.yml:196`. Modelo de ameaças: `docs/security/ameacas/v049-versao-patch-v2.md` (V1.1a e V1.1h).

Gatilhos: controles do Forge (a lista que decide a marca "sem guarda", lida pelo job de release do CI)

**afrouxamento real: não.** Nenhuma entrada saiu da lista e 9 entraram. Dos 10883 arquivos da árvore, nenhum deixou de ser guarda e 7 passaram a ser. A função nova `e_guarda` só soma casos ao casamento anterior. A troca na spec `v049-versao-escritor-unico-3.json` acompanha a linha mudada, com a mesma guarda e o mesmo teste.

- ci: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2 verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste diff.

**Algum caminho protegido pela catraca segue fora da lista?** Nenhum caminho escrito em `VIGIADOS_DO_ROTULO` (que contém `PROTEGIDOS`) nem em `SENSIVEIS` ficou de fora, e nenhum arquivo da árvore que a catraca protege também. `test_todo_caminho_que_a_catraca_protege_e_guarda` lê a constante da catraca, então um caminho novo lá sem par aqui reprova a suíte. Restam duas diferenças de forma, sem efeito de segurança:
- A catraca casa por prefixo e a lista casa o nome exato em quatro arquivos dela (`tests/catraca.py`, `tests/neutralidade.py`, `.github/dependabot.yml` e `.github/CODEOWNERS`). O que sobra é o vizinho de nome parecido (`.github/dependabot.yml.md`), que não faz o papel do arquivo; o teste de vizinhos o deixa fora de propósito.
- A forma compilada, tratada a seguir.

**`.pyc` e `.so` fora das pastas da lista podem ficar como estão?** Sim. A marca só diz à sessão aberta que ela não precisa reiniciar, e o código executável que essa sessão carrega do Forge mora em `bin/`, `hooks/`, `scripts/`, `migrations/` e `stacks/`, onde o prefixo já pega qualquer extensão. Fora delas, a forma compilada só poderia pesar em `tests/`, que o CI e o envio leem da árvore a cada execução. A catraca segue pedindo o rótulo para ela em qualquer pasta, e a árvore não tem nenhuma versionada. Se um dia a sessão carregar código de outra pasta, a pasta entra na lista.

**Sonda** em repositório descartável, `sem-guarda-cabe` entre dois commits:

| Mudança | Onde | Resultado |
|---|---|---|
| apagar, renomear para fora, mudar só o modo | os 9 caminhos novos (27 casos) | rc 1, caminho listado |
| submódulo no lugar da pasta | `migrations`, `.githooks`, `stacks` | rc 1, caminho listado |
| nome com acento, sem as aspas do git | `bin/` | rc 1, caminho listado |
| arquivo comum | `docs/` | rc 0 |

O nome entre aspas (A2 do review do PR 1694) está fechado, provado por `test_nome_com_acento_ou_aspas_e_guarda`. Os dois recomendados do parecer de segurança do PR 1694, ambos não exploráveis e anteriores a este diff, seguem como estavam e ficam fora desta etapa.

Teste no head: `tests.test_changelog_guarda`, 41 testes OK. Suíte (10 partes), mutação das quatro specs, instalação e catraca: verdes no CI do head; só `bateria (espera parecer)` estava pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Varredura de segredos local não rodou (ferramenta ausente no PATH); o diff não traz credencial.
