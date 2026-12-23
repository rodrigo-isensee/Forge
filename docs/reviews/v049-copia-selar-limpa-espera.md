---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: b26da56e388be21e9229ab0eaa64a0ef5129215d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-copia-selar-limpa-espera (E1.3466, PR 1679)

Revalidação da volta 1. Rodada 1 (E1.3456): reprovado em `dced0707`, por A1 (bloqueante) e A2 (recomendado); o texto dela está no commit `54f98bc6`.

## Revalidação (head b26da56e)
**Delta lido:** `forge-check parecer delta` deu `dced0707..b26da56e`, com `bin/forge-copia`, `tests/test_forge_copia_deps.py` e as specs `tests/mutantes/v049-copia-selar-limpa-espera.json` e `-4.json`. Fora do delta, li só as funções que ele toca e a classe `LimpaEspera`.

**A1, resolvido.** `conferir_espera` pede `manifesto(".", fp, sobe=True)`: o `OSError` da subpasta sobe, `selar_esperas` o trata como erro de sistema e a espera fica. Sondas refeitas com script próprio, em pasta temporária:
- S1, `os.open` da subpasta sobe EIO, e também EMFILE e EACCES: `ilegível (...)`, sem `apagada`, a espera fica; a rodada seguinte a promove. O mesmo com EIO no `os.listdir` da subpasta: a espera fica.
- S2, 40 níveis com `RLIMIT_NOFILE` 30: `ilegível (OSError: '[Errno 24] Too many open files')`, a árvore segue igual à lista; sem o limite, promove.

**A2, resolvido.** O `registro.json` sai por último. S3, `rmtree` com EIO: a linha diz `não consegui apagar`, o `registro.json` fica, e a segunda rodada diz a espera e a apaga.

**`manifesto()` para os outros usos: não mudou.** `sobe` é falso por padrão e só a conferência da espera o passa; a conferência do clone e a gravação do `manifesto.json` da espera chamam sem ele. Comparei a função de `dced0707` com a do head na mesma árvore, com a subpasta legível e com ela sem abrir: listas iguais.

## Escolhas do autor
**A recusa por falta de declaração fica mesmo com o modelo e a âncora no lugar: aceita.** Sem `modelo.conferencia` ou `modelo.ausentes`, o defeito é do `instalar.json` da vigente, e a conferência não chegou ao fim; apagar seria decidir sem ter conferido. O custo é só disco, e é temporário: na sonda, a repetida ficou sem a declaração e saiu como `já existe; apagada` assim que ela voltou. A linha da recusa diz o que falta. O tipo `Fica` põe essa decisão no motivo e absorve a exceção que a espera em escrita já tinha.

**`test_falha_ao_apagar_uma_nao_para_as_outras`: mudou só o gancho.** O `rmtree` agora recebe a subpasta e o fd da espera, e o gancho descobre a espera pelo fd. As asserções são as mesmas: o motivo de cada falha, a pasta que fica e a terceira espera apagada.

## Conferência
- **Afrouxamento real: não.** Nenhuma regra, invariante ou trava sai ou enfraquece; o delta apaga menos do que a rodada 1.
- **Link:** a espera é aberta sem seguir link, e o link dentro dela sai por `unlink`; `test_link_nao_e_seguido` cobre os dois.
- **Testes:** `LimpaEspera`, `Promover`, `PorProjeto` e `ManifestoPorFd`, 50 testes, OK. As guardas novas têm mutante na spec `-4.json`, e as quatro specs estão verdes no CI.
- **Tamanho:** `bin/forge-copia` +56 −11 no PR, um comportamento.
- **Limite declarado no PR:** a sobra que já perdeu outro arquivo, como o lockfile, é dita em toda rodada, mas só sai com o corte dos prazos (P4.5). Aceito: não é muda e está fora deste item.

## Parecer
**Aprovado.** A1 e A2 estão resolvidos, e o delta não traz achado novo.

`gh pr checks 1679` no head: tudo verde, só `bateria (espera parecer)` pendente, à espera do parecer.

- ci: b26da56e388be21e9229ab0eaa64a0ef5129215d verde
