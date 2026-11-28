---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 8481ef0666bca6b664e12e205d6e6ba0cc135c2c
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: forge-patch preparar (corte C1, E13.54)

## Achados
- A1 (bloqueante) bin/forge_patch.py:94 · o teste test_hooks.EscritaPublica.test_nenhum_hook_nem_script_usa_a_funcao falha no CI e local: chamada nova de `escrita_barrada` fora de bin/forge-check; volta ao modelo de ameaças (VV-3, C-1) ou a guarda muda com destaque.
- A2 (bloqueante) tests/test_forge_patch.py:1 · test_reval_delta.Guarda.test_caminho_de_texto_so_e_citado_como_a_lista_conhece falha no CI e local: o teste novo cita README.md 3 vezes e a lista CITACOES_CONHECIDAS diz 0; atualizar a lista ou tirar a citação.
- A3 (recomendado) tests/mutantes/v048-forge-patch-preparar-2.json:M11 · M11 e M21 morrem por erro (TypeError, FileExistsError escapando), não por asserção; vale ter a asserção explícita de rc 1 e saída vazia nesses dois casos, sem depender da exceção.

## Critério → teste → resultado
Sem especificação de UX para o pedido; as obrigações são as do desenho C1 (ARQUIVO-TRAVADO-APROVA-COM-COMANDO) e as guardas do diff.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Grava a ficha e imprime o comando com sha256, sem aplicar | Grava.test_patch_protegido_grava_... | n/a | passou |
| Ficha existente não é sobrescrita | Grava.test_ficha_existente_nao_e_sobrescrita | modo `x` | passou |
| Id fora de [a-z0-9-]{1,40} | Ficha.test_id_torto_recusa | id torto | passou |
| Patch por symlink, acima de 256 KiB, ficha acima do teto | Ficha.test_patch_por_link / test_patch_acima / test_ficha_inteira | máximo | passou |
| Fora da cópia vigente não imprime comando | Ficha.test_fora_da_copia_vigente..., LinhaDeComando | permissão | passou |
| Cópia fora das raízes, por symlink, subpasta, ramo de integração, árvore suja | classe Copia | permissão | passou |
| Patch: binário, renomeação, modo, symlink, curinga, fora da lista, livre, protegido, não aplica | classe Patch | vazio e limites | passou |
| Suíte inteira no CI | bateria do PR | n/a | falhou (A1, A2) |

## Cenários e resultado real
- ci: 8481ef0666bca6b664e12e205d6e6ba0cc135c2c vermelho (suíte parte 1/5 falhou nos dois testes de A1 e A2; parte 2/5 ainda pendente na leitura; demais verdes).
- Sondagem à mão: `com_controle` recusa \n, \r, U+2028, U+0085, \x0b, ESC, U+202E e NUL no motivo e no nome de arquivo, então a ficha não aceita campo injetado.
- Local: os 2 testes de A1 e A2 falham também na cópia de revisão.

## Vermelho antes do verde
`forge-testes --vermelho origin/develop --modulos test_forge_patch` rodado do `bin/` da cópia do head dá 25 "não prova (passa na base)": o script põe o próprio `bin/` no `sys.path` e o teste importa `forge_patch` da cópia do head, não da base. Rodado do `bin/forge-testes` da develop, contra a mesma cópia:
```
vermelho: base=9479650b4b82 head=8481ef0666bc módulos=test_forge_patch (restrito por --modulos)
revertidos à base: bin/forge-patch, bin/forge_patch.py, changelog.d/v048-forge-patch-preparar.md, docs/indice-forge.md
contagem: prova (API ausente)=26
```

## Mutantes declarados
`forge-mutante` das 3 specs (24 mutantes), saída 0:
```
M1..M24 · morreu (M11 e M21 · morreu · (erro) o teste declarado deu erro sob o mutante e passa sem ele)
```
`--cobertura --base 9479650b4b82`: todas as linhas de guarda do diff com mutante declarado; nenhuma sem cobertura.
