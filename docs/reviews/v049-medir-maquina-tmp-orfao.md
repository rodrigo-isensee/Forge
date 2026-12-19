---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-tmp-orfao
commit: 321a4749965a0b925424dc9cfa0760b26c89cdea
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2885, PR 1596, SIMPLIFICA-HOOKS lote 1, .tmp órfão do medir-maquina)

Primeira rodada, diff inteiro contra a `develop` (`573b5309..321a4749`, 4 arquivos, 83+ e 3-).

## Achados
- A1 (recomendado) hooks/medir-maquina.py:71 · o .tmp do hook morto por SIGKILL (timeout do PostToolUse) segue órfão, e um pid reutilizado faz o O_EXCL falhar e pula o aparar daquela chamada; fora do alcance da E1.2877 (declarado no PR); cartão para a 2.ª opção do corte (anotar apaga os .tmp antigos)

## Sondas

## Parecer
**Aprovado.** Faz o que a E1.2877 pede, nem mais nem menos: em `aparar`, escrita e `os.replace` num `try`; no `OSError`, `os.unlink(tmp)` e `raise`; o `__main__` segue engolindo o erro, sem saída e com código 0. 7 linhas de código, abaixo do teto H1. Não toca `hooks/conformidade.py` nem `hooks/hooks.json`.

- **afrouxamento real: não.** O hook continua sem bloquear e sem escrever na saída; a mudança só apaga o arquivo que ele próprio criou (aberto com `O_EXCL|O_NOFOLLOW`; o `unlink` remove o nome, nunca segue link). Nenhuma guarda sai nem fica mais frouxa.
- **Legibilidade e regras (leitura):** função continua pequena, comentário cita a ideia I-293; sem `except` mudo (o `raise` mantém o erro); `R-NEUTRO` sem termo de projeto.
- **Testes:** `MedirMaquinaTmpOrfao` cobre o ramo de falha por comportamento, nos dois níveis: o hook real em subprocesso (ambiente limpo, `python3 -I`, `os.replace` recusado) sai 0, sem saída, sem `.tmp` e com o arquivo intacto; e `aparar` direto propaga o `OSError` e apaga o `.tmp`. Rodei `python3 -m unittest tests.test_hook_medir_maquina_relogio tests.test_hook_medir_maquina`: 18 testes OK.
- **Guardas e mutantes:** as três linhas de guarda mudadas (`except OSError`, `os.unlink(tmp)`, `raise`) têm um mutante cada em `tests/mutantes/v049-medir-maquina-tmp.json`. Rodei `bin/forge-mutante tests/mutantes/v049-medir-maquina-tmp.json` no head: os três morreram (`hooks/medir-maquina.py:76`, `:77`, `:77`); o CI confirma em `mutação (specs do diff)` verde.
- **Commit e PR:** um commit, Conventional Commits em português, fragmento em `changelog.d/`; PR com critério de reversão e o limite do alcance (SIGKILL) declarado.
- **Ferramenta (citada, não refeita):** catraca, bateria (passos, verificações longas, python 3.14), instalação e as 10 partes da suíte verdes no run 50408585941 do head; `bateria (espera parecer)` aguarda os pareceres.

- ci: 321a4749965a0b925424dc9cfa0760b26c89cdea verde
