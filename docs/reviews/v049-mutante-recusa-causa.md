---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-recusa-causa
commit: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (a recusa sem a vez aconselha pela causa medida, PR 1712)

Etapa E1.3780, sobre a entrega da E1.3622. Lido o diff inteiro contra a base 9ed04c851: `bin/forge-mutante` (+11/-5), `tests/test_forge_mutante_teto.py`, duas specs de mutação e o fragmento do changelog.

## Achados
- A1 (recomendado) tests/test_placar_recusa_folga.py:30 · `FOLGA` é texto fixo: nenhum teste liga a recusa real do `forge-mutante` ao `linha_de_recusa` do placar. Se a frase mudar, a recusa passa a contar em `falhas=`. Vira cartão; a sonda deste review mostrou que hoje o placar a reconhece.

## Parecer
Aprovado, com um recomendado que não devolve a entrega.

### Faz o que a etapa pede?
Sim. Só a carga alta manda esperar a carga. A CPU estrangulada no cgroup e a falta de memória têm conselho próprio, e com duas causas saem os dois, na ordem das causas. O conselho nasce ao lado da causa em `teto_sem_vez` (`bin/forge-mutante:1960`), então os dois não se separam, e a `main` só imprime. Um comportamento, bem abaixo do teto de linhas.

### Há afrouxamento real?
afrouxamento real: não. A condição da recusa (`bin/forge-mutante:1959`), a medida, o teto, o piso e o código de saída 2 ficam iguais. Muda só o texto do conselho.

### A spec vizinha `v049-mutante-semaforo-real` pertence à entrega?
Sim. Dois mutantes dela trocavam trechos que este conserto reescreveu; sem a atualização, o trecho sumiria da fonte e as duas guardas (a carga e a memória na causa da recusa) ficariam sem prova. Só `de` e `para` mudam; guarda e teste citado são os mesmos. É o que a classe AR-12 pede. Conferi 530 mutantes de `tests/mutantes/` que miram `bin/forge-mutante` (os de troca única): cada trecho aparece uma única vez na fonte.

### O corte do placar é aceitável?
Sim. O corte de 200 caracteres já existia, só vale para a linha do placar, e a recusa no terminal sai inteira. Medi as mensagens reais dos cinco testes de conselho, passadas pelo `causa_da_recusa`, e o resultado difere do que o corpo do PR diz:
- só carga e só cgroup: causa e conselho saem inteiros (o cgroup, com a causa mais longa do semáforo, dá 195 caracteres);
- só memória: a causa sai inteira e o conselho é cortado;
- duas causas: nos dois pares testados, as duas causas saem inteiras e só o conselho se perde.

O que o placar precisa, a causa, fica. Vale corrigir o parágrafo de riscos no corpo do PR, sem commit novo.

### O teste que liga a mensagem real ao placar entra agora?
Não, vira cartão (A1). O contrato entre os dois (prefixo, frase e código 2) não mudou neste diff, a lacuna é anterior a ele, e a falha seria visível no placar, não silenciosa.

### Testes e mutantes
- `tests.test_forge_mutante_teto` e `tests.test_placar_recusa_folga` no head: 30 testes, OK.
- Spec nova rodada aqui: os cinco mutantes morreram. A mutação das duas specs do diff está verde no CI; a da spec vizinha não rodei aqui.

O merge com a `origin/develop` atual sai limpo.

- ci: 8dc1a9d34dd970f256a7091f4f35028098cb0ab0 verde
Run 51553347792: suíte 1-10/10, instalação, verificações longas e mutação das duas specs verdes. Pendente só a `bateria`, que espera este parecer.
