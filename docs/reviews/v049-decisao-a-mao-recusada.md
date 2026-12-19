---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: fd516a36fdfd813906bc9773d368b90247da080d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2791, PR 1579, revalidação da volta E1.2780)

## Achados
- A1 (recomendado) tests/mutantes/v049-decisao-a-mao-recusada-7.json:64 · a isenta de `meu.st_nlink > 1` é velha: o `forge-mutante --cobertura` diz que ela não cruza condição listada (a linha 1899 já é coberta por mutantes declarados). Tire-a da spec na próxima mexida.

## Parecer
Aprovado no head `fd516a36`, revalidação da volta E1.2780. afrouxamento real: não.

- ci: fd516a36fdfd813906bc9773d368b90247da080d verde
  run 50298513671 (headSha conferido): suíte 3.12 nas 10 partes, mutação das specs do diff (`-6.json` e `-7.json` inclusive), instalação e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

**Delta lido** (`forge-check parecer delta docs/reviews/v049-decisao-a-mao-recusada.md`, intervalo `c35e4d78..fd516a36`, no domínio: `changelog.d/v049-decisao-a-mao-recusada.md`, `hooks/conformidade.py`, `tests/mutantes/v049-decisao-a-mao-recusada-6.json`, `tests/mutantes/v049-decisao-a-mao-recusada-7.json`, `tests/test_decisao_a_mao_recusada.py`). Nada fora dele foi relido.

**A1 da rodada anterior (Edit por link que tira o prefixo passa): resolvido.** `acrescenta_decisao` agora chama `pedido_por_outro_nome` em toda escrita, sem o portão da frase. A função reconhece três casos: o link simbólico de `docs/pedidos/*.md` cujo `realpath` é o `alvo`, o que vale também para o destino pendente; a pasta `docs/pedidos` que é link, pelo `dirname` do `alvo`, só para `.md`; e o link duro pelo `samestat`, quando `st_nlink > 1`. As três sondas da rodada anterior (S1 simbólico pelo nome do pedido, S2 pelo nome de fora, S3 duro sem linha protegida) viraram subcasos de `test_pedido_por_outro_nome_sem_a_frase_na_escrita_bloqueia` e dão 2. Há também casos livres: o duro sem pedido, o arquivo novo fora, o `.txt` na pasta de pedidos, o link sem `.md` e o link para outro arquivo.

**Custo:** a busca roda em toda escrita sobre as três raízes. O custo é um `lstat` por pedido e um `stat` só quando o alvo tem mais de um nome. Isso é aceitável para o hook.

**Mutantes:** `forge-mutante --cobertura --base c35e4d78` deu as guardas do delta cobertas (`hooks/conformidade.py` 1893, 1899 e 1909) e a 1896 isenta, com motivo que confere: o nome regular com `realpath` igual ao alvo cai na condição da pasta ou no regex. A ressalva está no A1, a outra isenta, velha. Rodado nesta revisão: `python3 -m unittest tests.test_decisao_a_mao_recusada`, 17 OK.

**Teto (H1):** o delta de código tem cerca de 10 linhas em `hooks/conformidade.py`, um comportamento.

**Afrouxamento real: não.** O delta tira o portão da frase e, com isso, só alarga a recusa. Nenhum item de `invariantes` muda.
