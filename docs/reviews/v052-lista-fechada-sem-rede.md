---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: d2350b975199a1312290c6982973e8fbddd3d847
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, PR 2005 (E900.1086, parecer da E900.1107)

## Parecer
Aprovado, sem achados. Com o `origin` configurado e sem resposta, a leitura da lista fechada recusa e diz o que rodar e o que corrigir. É a saída A decidida em 30/12 e a parte 2 do E9 da ADR 0019. Um comportamento só, dentro do teto de tamanho.

afrouxamento real: não. A mudança só acrescenta uma recusa. Os casos que não recusam (sem `origin`, ou `origin` que responde) devolvem o mesmo que na base. Nenhum teste saiu, e o mutante que mudou de teste guarda a mesma linha.

### As perguntas do brief
**1. A diferença entre sem `origin`, `origin` sem resposta e config que não se lê está certa?** Sim. O código só consulta a config quando o `ls-remote` falha, e só o código 1 do `git config` (nenhuma chave `remote.origin.*`) conta como sem `origin`. Erro de leitura e tempo esgotado dão outro código e recusam. Sondas em repositórios descartáveis, com a lista `[7]` no ref local:

| Cópia | Base | Commit revisado |
|---|---|---|
| sem `origin` | `{7}` | `{7}` |
| `origin` vindo de um `include` da config da cópia | `{7}` | Recusa |
| `origin` na config da worktree | `{7}` | Recusa |
| worktree ligada, `origin` fora do ar | `{7}` | Recusa |
| `origin` em `http://` | `{7}` | Recusa |
| `origin` com endereço vazio | `{7}` | Recusa |
| `origin` só no arquivo antigo `.git/remotes` | `{7}` | `{7}` |

O último caso segue como antes e está declarado no corpo do PR. A cópia que perde o `origin` também segue como antes; pela decisão, quem a avalia é a segurança.

**2. A recusa chega a quem chama?** Sim, pela leitura. No `forge-check pr`, `pareceres_publicados` a devolve como motivo e `publicado_no_pr` reprova com ele, também para PR que está na lista. O `parecer agregar` sai com 1 e nada grava.

**3. Os testes antigos com asserção trocada perdem cobertura?** Não.
- **Isca e senha** (`rede_sem_isca`, `senha_sem_isca`): seguem conferindo que a isca não rodou e, na senha, que o servidor foi chamado. A leitura roda antes da conferência da isca, como na base.
- **Acento fora do UTF-8:** as três condições continuam; só a forma da falha mudou, de None para a recusa com o texto certo.
- **Protocolo `ext`:** ficou mais exigente. Antes aceitava qualquer retorno; agora exige a recusa, e a marca segue conferida.
- **Os três do `origin` inalcançável:** passam de valor local ou dormente para recusa, que é o pedido. O que cobriam (ref local e dormente) está no teste novo, no caso sem `origin`.

As conferências exigem o texto desta recusa, então outra recusa da mesma função não as deixa verdes.

**4. Trazer a develop de hoje muda o patch?** Não. Com `5aaf8f115f4a89cade139088033f58fe03ecf8c1` a junção sai sem conflito, e o `git patch-id --stable` é o mesmo antes e depois (`77b6002ce72c228d449f5fff4b20897bf5731d76`). Este PR não toca `tests/test_testes_tocados.py`, e as linhas que a develop mudou nele são de outros arquivos. A suíte da árvore junta não foi rodada aqui.

### Provas
- `python3 -m unittest tests.test_lista_fechada_sem_rede` no commit revisado: 7 testes, `OK`.
- O mesmo arquivo contra o código da base: falham 3 dos 7 testes (sem resposta, config ilegível e sem endereço), e os 4 que fixam o que não muda passam.
- A suíte e a mutação não foram rodadas aqui: valem as do CI do commit revisado, com as duas specs do diff verdes.

- ci: d2350b975199a1312290c6982973e8fbddd3d847 verde
