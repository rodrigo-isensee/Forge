---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: 5e029e594bca225d77afa753ad3be1856e5d0cc6
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, PR 1805 (E900.277, reavaliação da E900.471)

- ci: 5e029e594bca225d77afa753ad3be1856e5d0cc6 verde

## Achados
- A5 (recomendado) tests/test_forge_copia_varrer.py:1320 · os dois endereços do teste têm `@`; sem a parte `://` da regra em `sem_endereco`, ele e o do fechamento seguem passando (reproduzido). Somar uma chave com valor no caminho e sem `@`, como `url.https://h.invalid/SENHA-FALSA/.insteadOf`.

## Parecer
Aprovado. Os bloqueantes dos três pareceres estão fechados, os de código e de teste com teste que cai sem o conserto. A volta não abriu bloqueante novo.

afrouxamento real: não. A volta só acrescenta uma recusa (a releitura antes da busca) e muda o texto do motivo; nenhuma cópia que ficava passa a sair, e o `BLINDADO` está intacto.

Delta lido: `cdcfcfa6d..5e029e594`, pelo `forge-check parecer delta` (seis arquivos do domínio); contém o intervalo do brief, `0afc17349..5e029e594`. O que o parecer anterior aprovou segue valendo e não foi refeito.

### Bloqueantes anteriores
| Achado | Estado | Prova sem o conserto |
|---|---|---|
| Review A1 e QA A2: J4 e J5 sem provar a proteção | fechado | sem `core.fsmonitor=false`, cai o J4; sem `log.showSignature=false`, cai o J5 |
| Segurança A1 e QA A1: endereço no nome da chave | fechado | com a chave crua, caem o teste do `limpar` e `varrer` e o do fechamento |
| QA A3: nome de stack no parecer de segurança | fechado em `0afc17349` | sem teste novo; a neutralidade está verde na suíte do CI do head |

### J4 e J5
Voltam a provar a proteção. A config agora entra logo antes da `sujeira`, depois da leitura nova, como o parecer anterior pediu. Os mutantes antigos das duas opções, em `tests/mutantes/v049-copia-varrer-apagar-5.json` e `tests/mutantes/v049-copia-varrer-apagar-6.json`, fazem a mesma troca nos mesmos testes, então voltam a morrer. O fechamento ganhou a sua prova, pela config global, e ela também cai sem a opção do `fsmonitor`.

### Recomendados anteriores
- **Review A2 (valor do `core.hookspath` no `varrer`):** fechado na origem; com o valor de volta ao motivo, o teste cai.
- **Review A3 (documento do fechamento):** fechado; diz a causa e que repetir o comando não resolve.
- **Review A4 (`recortadas`):** fechado; devolve a lista, e cada teste abre o próprio `subTest`.
- **Segurança A2 (releitura antes da busca):** fechado; sem a releitura, caem os casos do clone e da worktree.
- **QA A4 (motivo claro):** o texto agora diz que nada se perdeu e o que fazer. **QA A5 (rever a lista de chaves):** fora do delta; o QA o pediu como cartão.

### Provas
- **CI do commit revisado:** as 10 partes da suíte, a mutação da lista do PR, a instalação, as verificações longas e a catraca, verdes. Uma rodada da catraca aberta três segundos antes falhou e foi substituída pela seguinte, verde no mesmo commit.
- **Rodado aqui:** `ConfigDaCopia`, `MarcaNoIndice`, J4, J5 e a classe `Teste` de `test_fechar_git_neutro` (43 testes, OK), e as proteções acima retiradas uma a uma numa árvore de rascunho.
- **Tamanho:** 25 linhas somadas em `bin/forge-copia` no PR inteiro, um comportamento só.
