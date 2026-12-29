---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-rele-status-estavel
commit: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, E900.636, PR 1934

Aprovado. Com o vizinho de caminho fundo ao lado, os dois módulos da limpeza caem na base e passam no head. Os testes seguem caindo quando a ferramenta passa a soltar cópia em uso. `bin/forge-copia` não muda no diff (`a6db72eb6..32c5be2ed`).

afrouxamento real: não. A ferramenta é a mesma, nenhuma asserção saiu e a mudança fica no apoio dos testes, que passa a tratar a leitura de caminho longo demais do `/proc` como já tratava a leitura negada. O comportamento da ferramenta nos dois casos tem teste próprio.

- ci: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a verde

Lido em `gh pr checks 1934`: concluídos e verdes, fora o `bateria`, que espera parecer. A mutação é a do CI: check-run `mutação (specs do diff) (tests/mutantes/v052-teste-rele-status-estavel.json)`, verde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Vizinho de caminho fundo não derruba a limpeza | CT-01 (voltas na base e no head) e `test_vizinho_de_caminho_fundo_nao_para_a_limpeza` | caminho acima de 4096 bytes | passou |
| Os testes não ficam cegos | CT-02 (mudanças de propósito na ferramenta) | cópia em uso | passou |
| A ferramenta segue segurando a cópia | `test_caminho_longo_demais_segura_e_diz_qual` | `fd`, `cwd` e `root` | passou |
| O apoio troca só o erro previsto | os dois testes de `ProcLegivel` | outro erro e caminho fora do `/proc` | passou |

## Cenários e resultado real

### CT-01: voltas com o vizinho ao lado
Módulos `tests.test_forge_copia_em_uso` e `tests.test_forge_copia_rele_status`, 5 voltas em cada lado, uma de cada vez, na mesma máquina carregada. O vizinho é um processo de verdade, fora das cópias, com a pasta atual e um descritor num caminho acima de 4096 bytes; antes das voltas, o `readlink` da pasta atual dele deu `ENAMETOOLONG`. A base é o `git archive` de `a6db72eb6`.

| Lado | Voltas | Testes por volta | Quedas por volta | Total de quedas |
|---|---|---|---|---|
| base | 5 | 23 | 31 | 155 |
| head | 5 | 26 | 0 | 0 |

Na base, a contagem inclui os subtestes: em cada volta, 25 quedas trazem `File name too long` e 6 são o preparo do subteste seguinte, que não cria a cópia porque a anterior ficou. Os 3 testes a mais do head são os novos.

### CT-02: a ferramenta mudada de propósito
Cada mudança em `bin/forge-copia`, só na cópia do QA, com o `tests.test_forge_copia_em_uso` do head; o arquivo foi restaurado ao fim e o `git status` saiu limpo.

| Mudança | Resultado | Testes que caíram |
|---|---|---|
| não segurar quem tem a cópia aberta | 6 falhas | arquivo aberto, git vivo, quem entra depois, sobra do lixo |
| não olhar `cwd` nem `root` | 8 falhas | git vivo, quem entra depois, sobra do lixo, leitura negada, caminho longo |
| erro de leitura soltar a cópia | 6 falhas | leitura negada, caminho longo |
| só a leitura negada soltar a cópia | 3 falhas | leitura negada |

### CT-03: vermelho antes do verde
`bin/forge-testes --vermelho a6db72eb6a688879da36fc1e0bd6d184b0ddb02e --modulos test_forge_copia_em_uso`, rc=0:

```
vermelho: base=a6db72eb6a68 head=32c5be2ed42f módulos=test_forge_copia_em_uso (restrito por --modulos)
revertidos à base: changelog.d/v052-teste-rele-status-estavel.md, tests/proc_legivel.py
mantidos no HEAD: tests/mutantes/v052-teste-rele-status-estavel.json, tests/test_forge_copia_em_uso.py
tests.test_forge_copia_em_uso.EmUso.test_vizinho_de_caminho_fundo_nao_para_a_limpeza · H=ok · B=erro · prova (exceção)
tests.test_forge_copia_em_uso.ProcLegivel.test_so_o_caminho_longo_do_proc_vira_processo_que_sumiu · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=1; prova (exceção)=1
```

Os 10 que passam na base são testes que já existiam e o `test_caminho_longo_demais_segura_e_diz_qual`, que fixa o comportamento atual da ferramenta e cai nas mudanças do CT-02.

### CT-04: cobertura dos mutantes
`bin/forge-mutante --cobertura --base a6db72eb6a688879da36fc1e0bd6d184b0ddb02e`, rc=0: a única condição Python mudada, em `tests/proc_legivel.py:22`, está coberta pela spec do diff. A spec traz ainda a guarda da ferramenta para o caminho longo.

## Não se aplica
Acessibilidade, permissões de usuário e E2E de tela: o diff só toca testes, spec de mutantes e fragmento do changelog.
