---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promove-dependencias
commit: c9ce93d834234ee86efc3ed974ef8434c17f6a67
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049-atalho-promove-dependencias (PR 1820, E1.3989, corte K4)

- ci: c9ce93d834234ee86efc3ed974ef8434c17f6a67 verde

## Achados
- A1 (recomendado) bin/forge-copia:1007 · Morte entre gravar `<chave>.manifesto.novo` e o rename deixa a sobra; daí toda passada recusa a chave com `FileExistsError` (reproduzido, 2 sessões) e nada em `bin/forge-copia` a apaga. O fechar agora pode matar a promoção nesse ponto. Cartão, de preferência antes do K3.
- A2 (recomendado) README.md:42 · O README descreve o que o laço e o fechar rodam e não cita a promoção nem o `promover-<projeto>.log`; só a ajuda do atalho cita. Acrescentar uma frase.

## Parecer
Aprovado, com dois achados recomendados. Li o diff de `001483881` a `c9ce93d83`. O commit seguinte da branch, `4a52c630f`, só traz o parecer de segurança.

### Perguntas do brief
| Pergunta | Resultado | Evidência |
|---|---|---|
| Teto do laço | 300 s por promoção | `scripts/jarvis:234`; `test_toda_promocao_tem_teto` |
| Teto do fechar | só o que sobra de `FORGE_LIMPEZA_TETO`, por último; sem sobra, não roda | `scripts/jarvis:186-187`; testes do teto estourado e da limpeza que come o teto |
| Código de saída da sessão | intacto com falha, teto estourado e pasta de estado sem escrita | a função sempre sai com 0; os testes exigem o 7 do `claude` falso |
| Processo órfão no fechar normal | não fica: a promoção está no grupo do laço, que o fechar mata | `test_fechar_mata_a_promocao_em_curso` |
| Processo órfão com o atalho morto por sinal | nenhum processo 12 s depois e nenhuma passada nova | sonda abaixo |
| Teste que cai sem o código | sim: 7 falhas e 1 erro em 14 com o `scripts/jarvis` da base; 14 verdes no head | rodei os dois |

**Sonda dos sinais.** Mandei o sinal ao atalho com uma promoção de 8 s em curso, viva antes dele:
- `SIGTERM`: a promoção morreu junto.
- `SIGHUP` e `SIGKILL`: ainda viva logo depois do sinal e ausente 12 s depois. A sonda não separa a morta da que terminou sozinha.
- Com `SIGKILL` não há trap: a promoção em curso pode ir até o fim, no máximo pelo teto. É o comportamento que o laço já tinha com a passada das cópias entregues.

### Desenho do K4
Cumprido: laço e fechar, `python3 -I` da ferramenta do plugin, teto, `FORGE_LIMPEZA=0`, só com pasta de verdade e não vazia. A conferência não abre subprocesso (`bin/forge-copia`, `conferir_espera`), então cortar a ferramenta não deixa neto copiando arquivos. A promoção real num projeto segue com o `devops-engineer`, antes da `main`, como diz o desenho.

### Achados
- **A1.** Pus a sobra à mão, na pasta das âncoras, e abri duas sessões com a `forge-copia` de verdade: nas duas, recusa e nenhum modelo. Não reproduzi a morte no instante exato, que é uma janela curta. O efeito é perder o reaproveitamento daquela chave, sem perda de trabalho. Não bloqueia: o defeito é anterior a este PR, está fora do arquivo dele, e a espera automática segue desligada. Correção: com a trava na mão, apagar a `.novo` velha antes de gravar.
- **Teto de 60 s no laço.** É o achado recomendado do parecer de segurança (`docs/security/v049-atalho-promove-dependencias.md`). Concordo e não o repito aqui.

### Checklist
- **Tamanho (H1).** `scripts/jarvis`: 17 linhas somadas e 2 retiradas; um comportamento só.
- **Mutantes.** As duas specs do item estão verdes no CI do sha revisado; não as rodei à mão. O corpo do PR ainda diz que não rodaram: atualizar antes do merge.
- **Lint.** `bash -n` e `shellcheck` sem apontamento em `scripts/jarvis`.
- **Suíte.** Lida no CI, não rodada à mão. Os checks de `c9ce93d83` terminaram verdes; só os de push na `develop` e a cobertura informativa foram pulados.
